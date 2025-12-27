export default function SummaryCard({ title, value, icon, bgColor, textColor }) {
  return (
    <div className="bg-dark-card border border-dark-border rounded-lg p-6 hover:border-gray-600 transition-colors">
      <div className="flex items-center justify-between mb-4">
        <div className={`${bgColor} ${textColor} w-12 h-12 rounded-lg flex items-center justify-center text-2xl`}>
          {icon}
        </div>
      </div>
      <h3 className="text-gray-400 text-sm font-medium mb-1">{title}</h3>
      <p className="text-3xl font-bold">{value}</p>
    </div>
  )
}
