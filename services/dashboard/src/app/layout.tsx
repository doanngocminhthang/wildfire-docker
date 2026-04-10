import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Cảnh báo sớm cháy rừng',
  description: 'Hệ thống giám sát và cảnh báo sớm cháy rừng — IoT/AI',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi">
      <body className="min-h-screen bg-gray-950 text-gray-100 antialiased">
        <nav className="border-b border-gray-800 bg-gray-900 px-6 py-3">
          <div className="mx-auto flex max-w-7xl items-center justify-between">
            <div className="flex items-center gap-3">
              <span className="text-2xl">🔥</span>
              <div>
                <h1 className="text-lg font-bold text-white">Wildfire Watch</h1>
                <p className="text-xs text-gray-400">Hệ thống cảnh báo sớm cháy rừng</p>
              </div>
            </div>
            <div className="flex gap-4 text-sm">
              <a href="/" className="text-gray-300 hover:text-white">Dashboard</a>
              <a href="/map" className="text-gray-300 hover:text-white">Bản đồ</a>
              <a href="/alerts" className="text-gray-300 hover:text-white">Cảnh báo</a>
            </div>
          </div>
        </nav>
        <main className="mx-auto max-w-7xl px-6 py-6">{children}</main>
      </body>
    </html>
  )
}
