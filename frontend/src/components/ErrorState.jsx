export default function ErrorState({ message }) {
  return (
    <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-8 text-center">
      <div className="text-4xl mb-4">⚠️</div>
      <h3 className="text-xl font-bold text-red-400 mb-2">Error Loading Data</h3>
      <p className="text-gray-300">{message || 'An unexpected error occurred'}</p>
    </div>
  )
}
