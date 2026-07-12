const STAGES = [
  { key: "ideas", icon: "▤", label: "أفكار بالشيت" },
  { key: "writing", icon: "✎", label: "قيد الكتابة والتصميم" },
  { key: "published", icon: "◆", label: "منشورة" },
  { key: "failed", icon: "!", label: "بحاجة مراجعة" },
];

export default function PipelineFlow({ counts }) {
  return (
    <div className="pipeline">
      <div className="pipeline-title">خط إنتاج المحتوى</div>
      <div className="pipeline-track">
        {STAGES.map((s, i) => {
          const count = counts[s.key] ?? 0;
          return (
            <div key={s.key} className={"pipeline-stage" + (count > 0 ? " done" : "")}>
              {i > 0 && <span className="pipeline-connector" />}
              <div className="pipeline-node">{s.icon}</div>
              <div className="pipeline-count">{count}</div>
              <div className="pipeline-label">{s.label}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
