import "./index.css";

function App() {
  return (
    <div className="flex h-full flex-col items-center justify-center gap-4">
      <div className="flex items-center gap-3">
        <div className="h-10 w-10 rounded-lg bg-brand-600" />
        <span className="text-2xl font-semibold tracking-tight">PixeSci</span>
      </div>
      <p className="text-sm text-gray-400">Scientific workflow orchestration engine</p>
      <span className="rounded-full bg-brand-900 px-3 py-1 text-xs font-medium text-brand-100">
        v0.1.0 — Phase 0 scaffold
      </span>
    </div>
  );
}

export default App;
