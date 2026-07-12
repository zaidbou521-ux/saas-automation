const LABELS = {
  published: "منشور",
  pending: "بانتظار المعالجة",
  generating: "قيد التوليد",
  failed: "فشل",
};

export default function StatusBadge({ status }) {
  return (
    <span className={`badge ${status}`}>
      <span className="badge-dot" />
      {LABELS[status] || status}
    </span>
  );
}
