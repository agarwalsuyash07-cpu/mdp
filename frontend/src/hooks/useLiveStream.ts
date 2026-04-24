import { useEffect } from "react";
import { api } from "../api/client";
import { liveStream } from "../api/stream";
import { useStore } from "../state/store";
import type { AlertEvent, Reading, WQIResult } from "../types";

export function useLiveStream() {
  const { pushReading, setReadings, pushAlert, setConnected, setLatestWQI } = useStore();

  useEffect(() => {
    let cancelled = false;

    // Hydrate history first so charts are populated immediately.
    api
      .get<Reading[]>("/readings?limit=120")
      .then((history) => {
        if (cancelled) return;
        setReadings(history);
        const latest = history[history.length - 1];
        if (!latest) return;
        return api.post<WQIResult>("/wqi/compute", {
          ph: latest.ph,
          turbidity: latest.turbidity,
          tds: latest.tds,
          temperature: latest.temperature,
        });
      })
      .then((res) => {
        if (!cancelled && res) setLatestWQI(res);
      })
      .catch(() => {});

    liveStream.connect();

    const offReading = liveStream.on("reading", (data) => {
      const r = data as Reading;
      if (r.wqi !== undefined) {
        setConnected(true);
        pushReading(r);
        // Fetch full WQI+explainability whenever we get a reading
        api
          .post<WQIResult>("/wqi/compute", {
            ph: r.ph,
            turbidity: r.turbidity,
            tds: r.tds,
            temperature: r.temperature,
          })
          .then((res) => setLatestWQI(res))
          .catch(() => {});
      }
    });

    const offAlert = liveStream.on("alert", (data) => {
      pushAlert(data as AlertEvent);
    });

    const offHb = liveStream.on("heartbeat", () => {
      setConnected(true);
    });

    return () => {
      cancelled = true;
      offReading();
      offAlert();
      offHb();
      liveStream.disconnect();
      setConnected(false);
    };
  }, [pushAlert, pushReading, setConnected, setLatestWQI, setReadings]);
}
