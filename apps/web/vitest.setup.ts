// Registers Testing Library matchers (toBeInTheDocument, …) for every Vitest file.
import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

afterEach(() => cleanup());
