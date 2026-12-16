// Las fechas se prueban con la zona horaria de Chile, igual que en producción.
process.env.TZ = "America/Santiago";

module.exports = {
  testEnvironment: "jsdom",
  setupFilesAfterEnv: ["<rootDir>/jest.setup.js"],
  moduleNameMapper: {
    "\\.(css)$": "<rootDir>/__mocks__/estiloMock.cjs",
    "\\.(jpg|jpeg|png|svg|webp)$": "<rootDir>/__mocks__/archivoMock.cjs",
  },
  testMatch: ["<rootDir>/src/__tests__/**/*.test.{js,jsx}"],
};
