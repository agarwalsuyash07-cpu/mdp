type Handler = (data: unknown) => void;

export class LiveStream {
  private es: EventSource | null = null;
  private handlers: Map<string, Handler[]> = new Map();
  private reconnectDelay = 2000;
  private stopped = false;

  connect(url = "/api/readings/stream") {
    this.stopped = false;
    this.es?.close();
    this.es = new EventSource(url);

    this.es.onmessage = (e) => this._dispatch("message", this.safeParse(e.data));

    ["reading", "alert", "heartbeat"].forEach((type) => {
      this.es!.addEventListener(type, (e: Event) => {
        const me = e as MessageEvent;
        const data = me.data ? this.safeParse(me.data) : {};
        this._dispatch(type, data);
      });
    });

    this.es.onerror = () => {
      this.es?.close();
      if (!this.stopped) {
        setTimeout(() => this.connect(url), this.reconnectDelay);
      }
    };
  }

  on(event: string, handler: Handler): () => void {
    const list = this.handlers.get(event) ?? [];
    list.push(handler);
    this.handlers.set(event, list);
    return () => {
      const updated = (this.handlers.get(event) ?? []).filter((h) => h !== handler);
      this.handlers.set(event, updated);
    };
  }

  disconnect() {
    this.stopped = true;
    this.es?.close();
  }

  private _dispatch(event: string, data: unknown) {
    (this.handlers.get(event) ?? []).forEach((h) => h(data));
  }

  private safeParse(raw: string): unknown {
    try {
      return JSON.parse(raw);
    } catch {
      return {};
    }
  }
}

export const liveStream = new LiveStream();
