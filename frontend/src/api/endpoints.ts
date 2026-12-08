
// Centralized API endpoint configuration.
// Paths are relative to VITE_API_BASE_URL.

export const endpoints = {
  // Authentication
  me: "/auth/me",

  // Master data
  facilities: "/facilities",
  medicines: "/medicines",
  suppliers: "/suppliers",

  // Inventory operations
  inventory: "/inventory/batches",
  consumption: "/consumption",

  // Intelligence engines
  forecasting: "/forecasting/predict",
  expiry: "/expiry/assess",
  redistribution: "/redistribution/network-stock",
  procurement: "/procurement/recommendation",
  decision: "/decision/facility",

  // Simulations
  simulations: "/simulations",

  // Analytics and alerts
  analytics: "/analytics/network",
  alerts: "/alerts/expiry",
} as const;
