import React from 'react'
import ReactDOM from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import App from './App'
import { ThemeProvider } from './theme/ThemeProvider'
import { ServiceProvider } from './contexts/ServiceContext'
import './theme/theme.css'
import './index.css'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
      staleTime: 300000, // Globally cache results for 5 minutes
      gcTime: 600000,   // Keep unused data in cache for 10 minutes
    },
    mutations: {
      retry: 1,
    },
  },
})

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ThemeProvider>
      <ServiceProvider>
        <QueryClientProvider client={queryClient}>
          <App />
        </QueryClientProvider>
      </ServiceProvider>
    </ThemeProvider>
  </React.StrictMode>,
)
