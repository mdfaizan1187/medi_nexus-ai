# AI and decision methodology

MediNexus AI uses explainable statistical and rule-based methods rather than presenting unvalidated model outputs as authoritative predictions.

## Demand forecasting

The forecasting engine consumes historical daily consumption for a facility/medicine pair and produces a horizon-based demand projection. It is a statistical baseline (including smoothing/trend handling where available), not a trained deep-learning model. Forecast quality depends on history length, missing days, seasonality and data correctness.

## Stockout indicators

Inventory metrics compare eligible usable stock with estimated daily demand and a configurable lead-time horizon. Expired, quarantined/recalled or otherwise ineligible batches must not be counted as usable stock. These indicators are estimates and should be reviewed by procurement/inventory staff.

## Expiry risk

Expiry assessment evaluates batch expiry timing and estimated consumption relative to the quantity on hand. FEFO ordering supports prioritizing stock that expires first. Risk estimates are sensitive to missing or inaccurate consumption history.

## Procurement

The procurement engine estimates inventory position, reorder point and a recommended replenishment quantity using eligible stock, active reservations, incoming purchase-order quantities, average daily demand and lead time. Recommendations are not purchase orders; the authorized user remains responsible for supplier, price and approval decisions.

## Redistribution

The redistribution engine compares facility-level supply and demand indicators to identify possible surplus and shortage opportunities. It is a baseline decision heuristic, not a guarantee of feasibility or an optimization result. Before movement, staff must validate remaining shelf life, quantities, reservations, transport, local regulations and approval requirements.

## Simulation

Scenario simulation evaluates altered demand/supply assumptions as an isolated calculation. Guest demo simulations are not persisted. Simulation output must not be treated as a stock transaction.

## Evaluation requirements before production use

For predictive accuracy claims, collect representative historical data and evaluate with chronological train/test splits. Report MAE/RMSE or suitable demand error metrics by medicine/facility, compare against a naïve baseline, track data completeness, and monitor drift. Do not display fabricated confidence scores or claim clinical accuracy.
