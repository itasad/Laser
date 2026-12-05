export function Card({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="rounded-[13px] bg-[#f4f1ff] p-[18px] text-gray-500 shadow-md">
      <h3 className="text-lg font-semibold text-slate-900">{title}</h3>
      <div style={{ color: '#888888', marginTop: 14 }}>{children}</div>
    </div>
  );
}
