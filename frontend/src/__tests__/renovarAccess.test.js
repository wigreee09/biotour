import axios from "axios";
import { renovarAccess } from "../services/api";
import { tokens } from "../services/tokens";

jest.mock("axios", () => {
  const instancia = { interceptors: { request: { use: jest.fn() }, response: { use: jest.fn() } } };
  return { __esModule: true, default: { create: () => instancia, post: jest.fn() } };
});

test("dos renovaciones simultáneas usan una sola petición (el refresh rota)", async () => {
  tokens.setRefresh("r1");
  axios.post.mockResolvedValue({ data: { access: "a2", refresh: "r2" } });
  const [x, y] = await Promise.all([renovarAccess(), renovarAccess()]);
  expect(axios.post).toHaveBeenCalledTimes(1);
  expect(x).toBe("a2");
  expect(y).toBe("a2");
  expect(tokens.getRefresh()).toBe("r2");
});
