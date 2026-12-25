import { useState, useEffect } from "react";
import { api } from "../services/api";
export function useApi(path: string) {
  const [data, set] = useState<any>();
  useEffect(() => {
    api(path)
      .then(set)
      .catch((e) => set({ error: e.message }));
  }, [path]);
  return data;
}
