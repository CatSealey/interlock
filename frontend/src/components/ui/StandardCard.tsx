import React from 'react'
import { Card } from './Card'

interface StandardCardProps {
  title: string
  subtitle?: string
  icon: React.ReactNode
  iconColor?: string
  children: React.ReactNode
  extra?: React.ReactNode
  noPadding?: boolean
  className?: string
}

/**
* A standardized card component for governance tabs to ensure UI consistency.
*/
export function StandardCard({
  title,
  subtitle,
  icon,
  iconColor = 'text-primary-600',
  children,
  extra,
  noPadding = false,
  className = ''
}: StandardCardProps) {
  return (
    <Card
      title={title}
      subtitle={subtitle}
      icon={icon}
      iconColor={iconColor}
      extra={extra}
      noPadding={noPadding}
      className={`shadow-md hover:shadow-lg transition-shadow duration-200 ${className}`}
    >
      {children}
    </Card>
  )
}
