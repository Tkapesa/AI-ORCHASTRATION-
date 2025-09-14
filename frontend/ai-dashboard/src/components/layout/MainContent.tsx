import React from 'react'
import { MobileMenuButton } from './Sidebar'

interface MainContentProps {
  children: React.ReactNode
}

export function MainContent({ children }: MainContentProps) {
  return (
    <main className="flex-1 flex flex-col min-h-0 bg-background">
      {/* Mobile header */}
      <div className="md:hidden p-4 border-b border-border bg-card/50 backdrop-blur-sm">
        <div className="flex items-center justify-between">
          <MobileMenuButton />
          <h1 className="text-lg font-semibold">AI Dashboard</h1>
          <div></div> {/* Spacer */}
        </div>
      </div>
      
      {/* Main content */}
      <div className="flex-1 overflow-auto">
        {children}
      </div>
    </main>
  )
}
