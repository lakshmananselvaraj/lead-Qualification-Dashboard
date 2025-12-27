export default function LoadingSkeleton({ className = '' }) {
  return (
    <div className={`animate-pulse bg-dark-border rounded-lg ${className}`} />
  )
}
