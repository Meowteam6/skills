/** @type {import('dependency-cruiser').IConfiguration} */
module.exports = {
  forbidden: [
    {
      name: "no-renderer-to-main",
      comment:
        "Renderer code must never import main-process code (not even types). Put shared types in src/shared. Importing main code into the renderer causes long tasks and jank.",
      severity: "error",
      from: { path: "^src/electron-renderer" },
      to: { path: "^src/electron-main" },
    },
    {
      name: "no-main-to-renderer",
      comment:
        "Main-process code must never import renderer code. Put shared code in src/shared.",
      severity: "error",
      from: { path: "^src/electron-main" },
      to: { path: "^src/electron-renderer" },
    },
  ],
  options: {
    tsConfig: { fileName: "tsconfig.json" },
    doNotFollow: { path: "node_modules" },
  },
};
