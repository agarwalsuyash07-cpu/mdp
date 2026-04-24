import { render } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { WQIGauge } from "../src/components/charts/WQIGauge";

describe("WQIGauge", () => {
  it("renders with Safe classification", () => {
    const { container } = render(<WQIGauge wqi={85} classification="Safe" />);
    expect(container.textContent).toContain("85.0");
    expect(container.textContent).toContain("Safe");
  });

  it("renders with Unsafe classification", () => {
    const { container } = render(<WQIGauge wqi={30} classification="Unsafe" />);
    expect(container.textContent).toContain("30.0");
    expect(container.textContent).toContain("Unsafe");
  });
});
