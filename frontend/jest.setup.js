import "@testing-library/jest-dom";
import { TextDecoder, TextEncoder } from "node:util";

// React Router 7 los necesita y jsdom no los trae.
Object.assign(globalThis, { TextEncoder, TextDecoder });
