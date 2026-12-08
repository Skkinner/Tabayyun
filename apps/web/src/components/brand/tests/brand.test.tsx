import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { BrandDivider, BrandLogo, BrandPattern } from "@/components/brand";

describe("BrandLogo", () => {
  it("renders the requested version with the brand name as alt text", () => {
    render(<BrandLogo variant="symbol" tone="reversed" size={40} />);
    const img = screen.getByRole("img");
    expect(img.getAttribute("src")).toContain("symbol-reversed");
    expect(img).toHaveAttribute("alt", expect.stringContaining("Tabayyun"));
    expect(img).toHaveAttribute("width", "40");
  });

  it("uses the small cut below 32 px", () => {
    render(<BrandLogo variant="symbol" size={20} />);
    expect(screen.getByRole("img").getAttribute("src")).toContain("symbol-small");
  });

  it("never renders the horizontal logo below its 160 px minimum", () => {
    render(<BrandLogo variant="horizontal" size={100} />);
    expect(screen.getByRole("img")).toHaveAttribute("width", "160");
  });

  it("is hidden from assistive tech when decorative", () => {
    const { container } = render(<BrandLogo variant="symbol" decorative />);
    expect(container.querySelector("img")).toHaveAttribute("alt", "");
  });
});

describe("Brand graphics", () => {
  it("pattern and divider are decorative", () => {
    const { container } = render(
      <>
        <BrandPattern tone="dark" />
        <BrandDivider />
      </>,
    );
    const hidden = container.querySelectorAll('[aria-hidden="true"]');
    expect(hidden.length).toBe(2);
  });
});
