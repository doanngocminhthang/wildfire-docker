export default function DashboardPage() {
  return (
    <div className="space-y-6">
      {/* Stats Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Trạm hoạt động" value="6" icon="📡" color="text-green-400" />
        <StatCard label="Cảnh báo hôm nay" value="--" icon="⚠️" color="text-yellow-400" />
        <StatCard label="Mức Critical" value="--" icon="🔥" color="text-red-400" />
        <StatCard label="Chờ xác nhận" value="--" icon="🔔" color="text-orange-400" />
      </div>

      {/* Recent Alerts */}
      <section className="rounded-xl border border-gray-800 bg-gray-900 p-6">
        <h2 className="mb-4 text-lg font-semibold text-white">Cảnh báo gần đây</h2>
        <p className="text-sm text-gray-400">
          Kết nối API tại <code className="rounded bg-gray-800 px-2 py-0.5">http://api:8000/api/v1/alerts</code> để hiển thị cảnh báo realtime.
        </p>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-gray-800 text-gray-400">
              <tr>
                <th className="pb-2 pr-4">Trạm</th>
                <th className="pb-2 pr-4">Mức độ</th>
                <th className="pb-2 pr-4">Nhiệt độ</th>
                <th className="pb-2 pr-4">Độ ẩm</th>
                <th className="pb-2 pr-4">CO₂</th>
                <th className="pb-2">Thời gian</th>
              </tr>
            </thead>
            <tbody className="text-gray-300">
              <tr className="border-b border-gray-800/50">
                <td className="py-2 pr-4">SS-001</td>
                <td className="py-2 pr-4"><RiskBadge level="critical" /></td>
                <td className="py-2 pr-4">58.2°C</td>
                <td className="py-2 pr-4">12%</td>
                <td className="py-2 pr-4">2100 ppm</td>
                <td className="py-2 text-gray-500">Demo data</td>
              </tr>
              <tr className="border-b border-gray-800/50">
                <td className="py-2 pr-4">TH-002</td>
                <td className="py-2 pr-4"><RiskBadge level="medium" /></td>
                <td className="py-2 pr-4">41.5°C</td>
                <td className="py-2 pr-4">28%</td>
                <td className="py-2 pr-4">850 ppm</td>
                <td className="py-2 text-gray-500">Demo data</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      {/* Station Map placeholder */}
      <section className="rounded-xl border border-gray-800 bg-gray-900 p-6">
        <h2 className="mb-4 text-lg font-semibold text-white">Bản đồ giám sát</h2>
        <div className="flex h-64 items-center justify-center rounded-lg bg-gray-800 text-gray-500">
          <p>🗺️ Tích hợp Leaflet map — xem trang /map</p>
        </div>
      </section>
    </div>
  )
}

function StatCard({ label, value, icon, color }: {
  label: string; value: string; icon: string; color: string
}) {
  return (
    <div className="rounded-xl border border-gray-800 bg-gray-900 p-5">
      <div className="flex items-center justify-between">
        <span className="text-2xl">{icon}</span>
        <span className={`text-2xl font-bold ${color}`}>{value}</span>
      </div>
      <p className="mt-2 text-sm text-gray-400">{label}</p>
    </div>
  )
}

function RiskBadge({ level }: { level: string }) {
  const colors: Record<string, string> = {
    safe: 'bg-green-900 text-green-300',
    low: 'bg-yellow-900 text-yellow-300',
    medium: 'bg-orange-900 text-orange-300',
    high: 'bg-red-900 text-red-300',
    critical: 'bg-red-950 text-red-200 animate-pulse',
  }
  return (
    <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-medium ${colors[level] ?? colors.safe}`}>
      {level.toUpperCase()}
    </span>
  )
}
