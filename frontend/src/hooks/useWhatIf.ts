import { useCallback, useState } from "react";
import { api } from "../api/client";
import type { WhatIfResult, WhatIfSuggestion } from "../types";

interface Params {
  ph: number;
  turbidity: number;
  tds: number;
  temperature: number;
}

export function useWhatIf(initial: Params) {
  const [params, setParams] = useState<Params>(initial);
  const [result, setResult] = useState<WhatIfResult | null>(null);
  const [suggestions, setSuggestions] = useState<WhatIfSuggestion[]>([]);
  const [loading, setLoading] = useState(false);

  const compute = useCallback(async (p: Params) => {
    setParams(p);
    setLoading(true);
    try {
      const r = await api.post<WhatIfResult>("/whatif/compute", p);
      setResult(r);
    } catch {}
    setLoading(false);
  }, []);

  const suggest = useCallback(async (p: Params) => {
    setLoading(true);
    try {
      const r = await api.post<{ suggestions: WhatIfSuggestion[]; projected_wqi: number; achieves_safe: boolean }>(
        "/whatif/suggest",
        p
      );
      setSuggestions(r.suggestions);
    } catch {}
    setLoading(false);
  }, []);

  return { params, result, suggestions, loading, compute, suggest };
}
