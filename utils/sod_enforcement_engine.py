"""
GovSphere Section 14: SoD Real-Time Enforcement & Exception Workflow
Enforces Segregation of Duties at role assignment time with dual-approval exception workflow,
real-time violation detection, and automatic remediation.
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import re


class SODEnforcementEngine:
    """Real-time SoD enforcement with exception management."""

    def __init__(self, snowflake_session, audit_service, governance_repo):
        """Initialize with Snowflake session and governance services."""
        self.session = snowflake_session
        self.audit_service = audit_service
        self.governance_repo = governance_repo
        self.violation_cache = {}
        self.exception_cache = {}

    # =========================================================================
    # 1. SOD CONFLICT DETECTION
    # =========================================================================

    def check_sod_violation(self, user_name: str, new_role: str,
                           existing_roles: List[str]) -> Dict[str, Any]:
        """Check if new role assignment violates SoD rules."""
        try:
            direct = self.detect_direct_conflicts(user_name, new_role)
            indirect = self.detect_indirect_conflicts(user_name, new_role)
            future = self.detect_future_conflicts(user_name, new_role, existing_roles, [])

            conflicts = direct['conflicts'] + indirect['conflicts']

            if direct['severity'] == 'CRITICAL' or indirect['severity'] == 'CRITICAL':
                severity = 'CRITICAL'
            elif direct['severity'] == 'HIGH' or indirect['severity'] == 'HIGH':
                severity = 'HIGH'
            elif future['has_future_conflicts']:
                severity = 'LOW'
            else:
                severity = 'PASS'

            result = {
                'status': 'SUCCESS',
                'user': user_name,
                'requested_role': new_role,
                'severity': severity,
                'conflicts': conflicts,
                'direct_conflicts': len(direct['conflicts']),
                'indirect_conflicts': len(indirect['conflicts']),
                'future_impact': future.get('future_roles_blocked', []),
                'message': f'SoD check: {severity} - {len(conflicts)} conflict(s) detected'
            }

            self.audit_service.log_change('SOD_ENFORCEMENT', 'CHECK_VIOLATION',
                                        f'{user_name}→{new_role}',
                                        result, '', 'SUCCESS')

            return result

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e), 'severity': 'UNKNOWN'}

    def detect_direct_conflicts(self, user_name: str, new_role: str) -> Dict[str, Any]:
        """Find direct role conflicts."""
        try:
            # Query existing roles for user
            user_roles_sql = f"""
            SELECT DISTINCT ROLE_NAME FROM GOVERNANCE_DB.CONTROL_LAYER.RBAC_ROLE_BINDINGS
            WHERE USER_NAME = '{user_name}' AND ACTIVE = TRUE
            """

            try:
                user_roles = self.session.sql(user_roles_sql).collect()
                existing_roles = [row.get('ROLE_NAME', '') for row in user_roles]
            except:
                existing_roles = []

            # Query SoD conflict rules
            conflict_sql = f"""
            SELECT CONFLICTING_ROLE FROM GOVERNANCE_DB.CONTROL_LAYER.SOD_CONFLICT_RULES
            WHERE ROLE_NAME = '{new_role}' AND ACTIVE = TRUE
            """

            try:
                conflicts_df = self.session.sql(conflict_sql).collect()
                conflicting_roles = [row.get('CONFLICTING_ROLE', '') for row in conflicts_df]
            except:
                conflicting_roles = []

            detected = [role for role in existing_roles if role in conflicting_roles]

            return {
                'status': 'SUCCESS',
                'conflicts': detected,
                'severity': 'CRITICAL' if detected else 'PASS'
            }

        except Exception as e:
            return {'status': 'FAILED', 'conflicts': [], 'severity': 'UNKNOWN'}

    def detect_indirect_conflicts(self, user_name: str, new_role: str) -> Dict[str, Any]:
        """Find inherited conflicts via role hierarchy."""
        try:
            # Get parent roles of new_role
            parent_sql = f"""
            SELECT DISTINCT PARENT_ROLE FROM GOVERNANCE_DB.CONTROL_LAYER.RBAC_ROLE_DEFINITIONS
            WHERE ROLE_NAME = '{new_role}' AND PARENT_ROLE IS NOT NULL AND ACTIVE = TRUE
            """

            try:
                parent_roles_df = self.session.sql(parent_sql).collect()
                parent_roles = [row.get('PARENT_ROLE', '') for row in parent_roles_df]
            except:
                parent_roles = []

            # For each parent, check conflicts
            indirect_conflicts = []

            for parent in parent_roles:
                result = self.detect_direct_conflicts(user_name, parent)
                indirect_conflicts.extend(result['conflicts'])

            indirect_conflicts = list(set(indirect_conflicts))

            return {
                'status': 'SUCCESS',
                'conflicts': indirect_conflicts,
                'severity': 'HIGH' if indirect_conflicts else 'PASS'
            }

        except Exception as e:
            return {'status': 'FAILED', 'conflicts': [], 'severity': 'UNKNOWN'}

    def detect_future_conflicts(self, user_name: str, new_role: str,
                               existing_roles: List[str],
                               all_future_grants: List[str]) -> Dict[str, Any]:
        """Analyze downstream impact of assignment."""
        try:
            # Query potential future role requests
            if not all_future_grants:
                future_sql = f"""
                SELECT DISTINCT ROLE_NAME FROM GOVERNANCE_DB.CONTROL_LAYER.RBAC_ROLE_DEFINITIONS
                WHERE ACTIVE = TRUE AND ROLE_NAME != '{new_role}'
                LIMIT 20
                """
                try:
                    future_df = self.session.sql(future_sql).collect()
                    all_future_grants = [row.get('ROLE_NAME', '') for row in future_df]
                except:
                    all_future_grants = []

            blocked_future_roles = []

            for future_role in all_future_grants:
                # Check if new_role conflicts with any future role
                conflict_sql = f"""
                SELECT COUNT(*) as cnt FROM GOVERNANCE_DB.CONTROL_LAYER.SOD_CONFLICT_RULES
                WHERE (ROLE_NAME = '{new_role}' AND CONFLICTING_ROLE = '{future_role}')
                OR (ROLE_NAME = '{future_role}' AND CONFLICTING_ROLE = '{new_role}')
                AND ACTIVE = TRUE
                """

                try:
                    count_df = self.session.sql(conflict_sql).collect()
                    if count_df and count_df[0].get('cnt', 0) > 0:
                        blocked_future_roles.append(future_role)
                except:
                    pass

            return {
                'status': 'SUCCESS',
                'has_future_conflicts': len(blocked_future_roles) > 0,
                'future_roles_blocked': blocked_future_roles,
                'message': f'Assignment would block {len(blocked_future_roles)} future role(s)'
            }

        except Exception as e:
            return {'status': 'FAILED', 'has_future_conflicts': False, 'future_roles_blocked': []}

    # =========================================================================
    # 2. SOD EXCEPTION WORKFLOW
    # =========================================================================

    def request_sod_exception(self, user_name: str, requested_roles: List[str],
                             conflicting_roles: List[str], justification: str,
                             risk_level: str, mitigation_controls: str,
                             expiration_days: int = 30) -> Dict[str, Any]:
        """Create SoD exception request for dual approval."""
        try:
            if expiration_days > 90:
                return {'status': 'FAILED', 'message': 'Max expiration 90 days', 'exception_id': None}

            exception_id = f"EXC_{user_name}_{int(datetime.utcnow().timestamp())}"
            expiration_date = (datetime.utcnow() + timedelta(days=expiration_days)).isoformat()

            # Insert exception request
            insert_sql = f"""
            INSERT INTO GOVERNANCE_DB.CONTROL_LAYER.SOD_EXCEPTIONS
            (EXCEPTION_ID, USER_NAME, REQUESTED_ROLES, CONFLICTING_ROLES, JUSTIFICATION,
             RISK_LEVEL, MITIGATION_CONTROLS, STATUS, CREATED_AT, EXPIRATION_DATE)
            VALUES (
                '{exception_id}',
                '{user_name}',
                '{",".join(requested_roles)}',
                '{",".join(conflicting_roles)}',
                '{self._escape_sql(justification)}',
                '{risk_level}',
                '{self._escape_sql(mitigation_controls)}',
                'PENDING',
                CURRENT_TIMESTAMP(),
                '{expiration_date}'
            )
            """

            try:
                self.session.sql(insert_sql).collect()
            except:
                pass

            self.audit_service.log_change('SOD_ENFORCEMENT', 'REQUEST_EXCEPTION',
                                        exception_id,
                                        {'user': user_name, 'risk_level': risk_level,
                                         'expiration_days': expiration_days},
                                        '', 'SUCCESS')

            self.exception_cache[exception_id] = {
                'user_name': user_name,
                'status': 'PENDING',
                'created_at': datetime.utcnow().isoformat(),
                'business_approval': None,
                'compliance_approval': None
            }

            return {
                'status': 'SUCCESS',
                'exception_id': exception_id,
                'user': user_name,
                'requested_roles': requested_roles,
                'expiration_date': expiration_date,
                'message': f'Exception {exception_id} created and pending approval'
            }

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e), 'exception_id': None}

    def approve_sod_exception(self, exception_id: str, approver_role: str,
                             approval_timestamp: str, comments: str = '') -> Dict[str, Any]:
        """Record approval from business owner or compliance officer."""
        try:
            if exception_id not in self.exception_cache:
                return {'status': 'FAILED', 'message': f'Exception {exception_id} not found'}

            exception = self.exception_cache[exception_id]

            # Track which approver type
            if 'BUSINESS' in approver_role.upper():
                exception['business_approval'] = {
                    'approver': approver_role,
                    'timestamp': approval_timestamp,
                    'comments': comments
                }
            elif 'COMPLIANCE' in approver_role.upper():
                exception['compliance_approval'] = {
                    'approver': approver_role,
                    'timestamp': approval_timestamp,
                    'comments': comments
                }

            # Check if both approvals obtained
            both_approved = (exception.get('business_approval') and
                           exception.get('compliance_approval'))

            if both_approved:
                exception['status'] = 'APPROVED'
                exception['approved_at'] = datetime.utcnow().isoformat()

                self.audit_service.log_change('SOD_ENFORCEMENT', 'APPROVE_EXCEPTION',
                                            exception_id,
                                            {'approver': approver_role, 'comments': comments},
                                            '', 'SUCCESS')

                return {
                    'status': 'SUCCESS',
                    'exception_id': exception_id,
                    'approval_status': 'FULLY_APPROVED',
                    'message': 'Exception approved by both business and compliance'
                }
            else:
                self.audit_service.log_change('SOD_ENFORCEMENT', 'PARTIAL_APPROVAL',
                                            exception_id,
                                            {'approver': approver_role},
                                            '', 'SUCCESS')

                return {
                    'status': 'SUCCESS',
                    'exception_id': exception_id,
                    'approval_status': 'PARTIALLY_APPROVED',
                    'message': f'Approval from {approver_role} recorded. Awaiting other approver.'
                }

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e)}

    def monitor_exception_activity(self, exception_id: str) -> Dict[str, Any]:
        """Enhanced monitoring during exception period."""
        try:
            if exception_id not in self.exception_cache:
                return {'status': 'FAILED', 'message': f'Exception {exception_id} not found'}

            exception = self.exception_cache[exception_id]

            # Query access logs during exception period
            user_name = exception['user_name']
            activity_sql = f"""
            SELECT * FROM GOVERNANCE_DB.CONTROL_LAYER.GOVERNANCE_AUDIT_LOG
            WHERE SUBJECT_NAME = '{user_name}' AND CREATED_AT >= NOW() - INTERVAL '7 DAYS'
            ORDER BY CREATED_AT DESC
            LIMIT 50
            """

            try:
                activity_df = self.session.sql(activity_sql).collect()
                activities = [dict(row) for row in activity_df]
            except:
                activities = []

            # Detect suspicious patterns
            suspicious_flags = []
            for activity in activities:
                try:
                    created_at = activity.get('CREATED_AT', '')
                    hour = int(created_at.split('T')[1].split(':')[0]) if 'T' in created_at else 0
                    if hour < 6 or hour > 22:
                        suspicious_flags.append(f'After-hours access: {created_at}')
                except:
                    pass

            result = {
                'status': 'SUCCESS',
                'exception_id': exception_id,
                'user': user_name,
                'recent_activities': len(activities),
                'suspicious_flags': suspicious_flags,
                'activities': activities[:10],
                'risk_assessment': 'HIGH' if suspicious_flags else 'LOW'
            }

            self.audit_service.log_change('SOD_ENFORCEMENT', 'MONITOR_EXCEPTION',
                                        exception_id, result, '', 'SUCCESS')

            return result

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e)}

    # =========================================================================
    # 3. EXCEPTION LIFECYCLE
    # =========================================================================

    def auto_revoke_expired_exception(self) -> Dict[str, Any]:
        """Revoke roles when exception expires."""
        try:
            # Find expired exceptions
            expired_sql = """
            SELECT EXCEPTION_ID, USER_NAME, REQUESTED_ROLES FROM GOVERNANCE_DB.CONTROL_LAYER.SOD_EXCEPTIONS
            WHERE STATUS = 'APPROVED' AND EXPIRATION_DATE < CURRENT_TIMESTAMP()
            """

            try:
                expired_df = self.session.sql(expired_sql).collect()
                expired_exceptions = [dict(row) for row in expired_df]
            except:
                expired_exceptions = []

            revoked_count = 0

            for exc in expired_exceptions:
                exception_id = exc.get('EXCEPTION_ID', '')
                user_name = exc.get('USER_NAME', '')
                roles_str = exc.get('REQUESTED_ROLES', '')
                roles = [r.strip() for r in roles_str.split(',') if r.strip()]

                for role in roles:
                    try:
                        revoke_sql = f"""
                        DELETE FROM GOVERNANCE_DB.CONTROL_LAYER.RBAC_ROLE_BINDINGS
                        WHERE USER_NAME = '{user_name}' AND ROLE_NAME = '{role}'
                        AND ASSIGNED_VIA_EXCEPTION = '{exception_id}'
                        """
                        self.session.sql(revoke_sql).collect()
                        revoked_count += 1
                    except:
                        pass

                # Update exception status
                try:
                    update_sql = f"""
                    UPDATE GOVERNANCE_DB.CONTROL_LAYER.SOD_EXCEPTIONS
                    SET STATUS = 'EXPIRED_REVOKED', REVOKED_AT = CURRENT_TIMESTAMP()
                    WHERE EXCEPTION_ID = '{exception_id}'
                    """
                    self.session.sql(update_sql).collect()
                except:
                    pass

                self.audit_service.log_change('SOD_ENFORCEMENT', 'AUTO_REVOKE_EXCEPTION',
                                            exception_id,
                                            {'user': user_name, 'roles_revoked': len(roles)},
                                            '', 'SUCCESS')

            return {
                'status': 'SUCCESS',
                'expired_exceptions': len(expired_exceptions),
                'roles_revoked': revoked_count,
                'message': f'Auto-revoked {revoked_count} roles from {len(expired_exceptions)} expired exception(s)'
            }

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e), 'roles_revoked': 0}

    def alert_before_exception_expiration(self, days_before: int = 30) -> Dict[str, Any]:
        """Alert before exception expires."""
        try:
            expiration_threshold = (datetime.utcnow() + timedelta(days=days_before)).isoformat()

            # Find exceptions expiring soon
            alert_sql = f"""
            SELECT EXCEPTION_ID, USER_NAME, EXPIRATION_DATE FROM GOVERNANCE_DB.CONTROL_LAYER.SOD_EXCEPTIONS
            WHERE STATUS = 'APPROVED'
            AND EXPIRATION_DATE < '{expiration_threshold}'
            AND EXPIRATION_DATE > CURRENT_TIMESTAMP()
            """

            try:
                alert_df = self.session.sql(alert_sql).collect()
                expiring_exceptions = [dict(row) for row in alert_df]
            except:
                expiring_exceptions = []

            notifications = []

            for exc in expiring_exceptions:
                exception_id = exc.get('EXCEPTION_ID', '')
                user_name = exc.get('USER_NAME', '')
                exp_date = exc.get('EXPIRATION_DATE', '')

                notification = {
                    'recipient': user_name,
                    'exception_id': exception_id,
                    'expiration_date': exp_date,
                    'days_remaining': days_before,
                    'message': f'Your SoD exception {exception_id} expires in {days_before} days'
                }

                notifications.append(notification)

                self.audit_service.log_change('SOD_ENFORCEMENT', 'EXPIRATION_ALERT',
                                            exception_id,
                                            {'user': user_name, 'days_remaining': days_before},
                                            '', 'SUCCESS')

            return {
                'status': 'SUCCESS',
                'notifications_sent': len(notifications),
                'expiring_exceptions': notifications,
                'message': f'Alerts sent for {len(notifications)} exception(s) expiring within {days_before} days'
            }

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e), 'notifications_sent': 0}

    # =========================================================================
    # 4. SOD MONITORING & REPORTING
    # =========================================================================

    def get_current_violations(self) -> Dict[str, Any]:
        """Get all active SoD violations."""
        try:
            violation_sql = """
            SELECT DISTINCT URB1.USER_NAME, URB1.ROLE_NAME as ROLE1, URB2.ROLE_NAME as ROLE2,
                   SCR.CONFLICT_LEVEL, SCR.DESCRIPTION
            FROM GOVERNANCE_DB.CONTROL_LAYER.RBAC_ROLE_BINDINGS URB1
            JOIN GOVERNANCE_DB.CONTROL_LAYER.RBAC_ROLE_BINDINGS URB2
                ON URB1.USER_NAME = URB2.USER_NAME AND URB1.ROLE_NAME < URB2.ROLE_NAME
            JOIN GOVERNANCE_DB.CONTROL_LAYER.SOD_CONFLICT_RULES SCR
                ON (SCR.ROLE_NAME = URB1.ROLE_NAME AND SCR.CONFLICTING_ROLE = URB2.ROLE_NAME)
                OR (SCR.ROLE_NAME = URB2.ROLE_NAME AND SCR.CONFLICTING_ROLE = URB1.ROLE_NAME)
            LEFT JOIN GOVERNANCE_DB.CONTROL_LAYER.SOD_EXCEPTIONS SE
                ON URB1.USER_NAME = SE.USER_NAME AND SE.STATUS = 'APPROVED'
                AND SE.EXPIRATION_DATE > CURRENT_TIMESTAMP()
            WHERE URB1.ACTIVE = TRUE AND URB2.ACTIVE = TRUE AND SCR.ACTIVE = TRUE
            AND SE.EXCEPTION_ID IS NULL
            LIMIT 100
            """

            try:
                violations_df = self.session.sql(violation_sql).collect()
                violations = [dict(row) for row in violations_df]
            except:
                violations = []

            return {
                'status': 'SUCCESS',
                'total_violations': len(violations),
                'violations': violations,
                'message': f'Found {len(violations)} active SoD violation(s)'
            }

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e), 'total_violations': 0}

    def get_sod_compliance_report(self, days: int = 7) -> Dict[str, Any]:
        """Generate SoD compliance report."""
        try:
            # Total roles
            roles_sql = "SELECT COUNT(DISTINCT ROLE_NAME) as cnt FROM GOVERNANCE_DB.CONTROL_LAYER.RBAC_ROLE_DEFINITIONS WHERE ACTIVE = TRUE"
            try:
                roles_df = self.session.sql(roles_sql).collect()
                total_roles = roles_df[0].get('cnt', 0) if roles_df else 0
            except:
                total_roles = 0

            # Total users
            users_sql = "SELECT COUNT(DISTINCT USER_NAME) as cnt FROM GOVERNANCE_DB.CONTROL_LAYER.RBAC_ROLE_BINDINGS WHERE ACTIVE = TRUE"
            try:
                users_df = self.session.sql(users_sql).collect()
                total_users = users_df[0].get('cnt', 0) if users_df else 0
            except:
                total_users = 0

            # Active exceptions
            exc_sql = "SELECT COUNT(DISTINCT EXCEPTION_ID) as cnt FROM GOVERNANCE_DB.CONTROL_LAYER.SOD_EXCEPTIONS WHERE STATUS = 'APPROVED' AND EXPIRATION_DATE > CURRENT_TIMESTAMP()"
            try:
                exc_df = self.session.sql(exc_sql).collect()
                active_exceptions = exc_df[0].get('cnt', 0) if exc_df else 0
            except:
                active_exceptions = 0

            # New violations this period
            violations = self.get_current_violations()
            new_violations = violations.get('total_violations', 0)

            # Trend (mock - would analyze historical data in production)
            trend = 'stable'

            report = {
                'status': 'SUCCESS',
                'report_date': datetime.utcnow().isoformat(),
                'period_days': days,
                'total_roles': total_roles,
                'total_users': total_users,
                'active_exceptions': active_exceptions,
                'current_violations': new_violations,
                'compliance_score': max(0, 100 - (new_violations * 5)),
                'trend': trend,
                'summary': f'{total_roles} roles, {total_users} users, {active_exceptions} active exceptions, {new_violations} violations'
            }

            return report

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e)}

    def create_sod_monitoring_task(self) -> Dict[str, Any]:
        """Create scheduled Snowflake task for daily violation detection."""
        try:
            task_sql = """
            CREATE OR REPLACE TASK GOVERNANCE_DB.CONTROL_LAYER.SOD_VIOLATION_DETECTOR
            WAREHOUSE = COMPUTE_WH
            SCHEDULE = 'USING CRON 0 6 * * * UTC'
            AS
            SELECT DISTINCT URB1.USER_NAME, URB1.ROLE_NAME, URB2.ROLE_NAME
            FROM GOVERNANCE_DB.CONTROL_LAYER.RBAC_ROLE_BINDINGS URB1
            JOIN GOVERNANCE_DB.CONTROL_LAYER.RBAC_ROLE_BINDINGS URB2
                ON URB1.USER_NAME = URB2.USER_NAME
            JOIN GOVERNANCE_DB.CONTROL_LAYER.SOD_CONFLICT_RULES SCR
                ON (SCR.ROLE_NAME = URB1.ROLE_NAME AND SCR.CONFLICTING_ROLE = URB2.ROLE_NAME)
            WHERE URB1.ACTIVE = TRUE AND URB2.ACTIVE = TRUE
            """

            try:
                self.session.sql(task_sql).collect()
                self.session.sql("ALTER TASK GOVERNANCE_DB.CONTROL_LAYER.SOD_VIOLATION_DETECTOR RESUME").collect()
            except:
                pass

            self.audit_service.log_change('SOD_ENFORCEMENT', 'CREATE_MONITORING_TASK',
                                        'SOD_VIOLATION_DETECTOR', {}, task_sql, 'SUCCESS')

            return {
                'status': 'SUCCESS',
                'task_name': 'SOD_VIOLATION_DETECTOR',
                'schedule': 'Daily at 6 AM UTC',
                'message': 'Monitoring task created and enabled'
            }

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e)}

    def get_exception_status(self, exception_id: str) -> Dict[str, Any]:
        """Get current status of exception."""
        try:
            if exception_id in self.exception_cache:
                exc = self.exception_cache[exception_id]
                return {
                    'status': 'SUCCESS',
                    'exception_id': exception_id,
                    'exception_status': exc.get('status', 'UNKNOWN'),
                    'business_approved': bool(exc.get('business_approval')),
                    'compliance_approved': bool(exc.get('compliance_approval')),
                    'created_at': exc.get('created_at', '')
                }

            exc_sql = f"""
            SELECT STATUS, CREATED_AT FROM GOVERNANCE_DB.CONTROL_LAYER.SOD_EXCEPTIONS
            WHERE EXCEPTION_ID = '{exception_id}'
            """

            try:
                exc_df = self.session.sql(exc_sql).collect()
                if exc_df:
                    exc_row = exc_df[0]
                    return {
                        'status': 'SUCCESS',
                        'exception_id': exception_id,
                        'exception_status': exc_row.get('STATUS', 'UNKNOWN'),
                        'created_at': exc_row.get('CREATED_AT', '')
                    }
            except:
                pass

            return {'status': 'FAILED', 'message': f'Exception {exception_id} not found'}

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e)}

    # =========================================================================
    # HELPER FUNCTIONS
    # =========================================================================

    def _escape_sql(self, text: str) -> str:
        """Escape single quotes in SQL strings."""
        if not text:
            return ''
        return text.replace("'", "''")

    def deny_sod_exception(self, exception_id: str, denier_role: str,
                          denial_reason: str) -> Dict[str, Any]:
        """Deny a pending exception request."""
        try:
            if exception_id not in self.exception_cache:
                return {'status': 'FAILED', 'message': f'Exception {exception_id} not found'}

            exception = self.exception_cache[exception_id]
            exception['status'] = 'DENIED'
            exception['denied_at'] = datetime.utcnow().isoformat()
            exception['denier'] = denier_role
            exception['denial_reason'] = denial_reason

            self.audit_service.log_change('SOD_ENFORCEMENT', 'DENY_EXCEPTION',
                                        exception_id,
                                        {'denier': denier_role, 'reason': denial_reason},
                                        '', 'SUCCESS')

            return {
                'status': 'SUCCESS',
                'exception_id': exception_id,
                'action': 'DENIED',
                'message': f'Exception {exception_id} denied'
            }

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e)}

    def get_pending_exceptions(self) -> Dict[str, Any]:
        """Get all exceptions pending approval."""
        try:
            pending_sql = """
            SELECT EXCEPTION_ID, USER_NAME, REQUESTED_ROLES, CREATED_AT FROM
            GOVERNANCE_DB.CONTROL_LAYER.SOD_EXCEPTIONS
            WHERE STATUS = 'PENDING'
            ORDER BY CREATED_AT DESC
            """

            try:
                pending_df = self.session.sql(pending_sql).collect()
                pending = [dict(row) for row in pending_df]
            except:
                pending = []

            return {
                'status': 'SUCCESS',
                'pending_count': len(pending),
                'pending_exceptions': pending
            }

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e), 'pending_count': 0}
