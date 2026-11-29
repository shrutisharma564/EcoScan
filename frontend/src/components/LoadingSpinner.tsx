export default function LoadingSpinner({ label = "Loading..." }: { label?: string }) {
  return <div className="spinner-wrap" role="status"><div className="spinner" /><span>{label}</span></div>;
}
