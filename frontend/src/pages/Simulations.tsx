
import { useEffect, useState, type FormEvent } from "react";

import { api, getList, getErrorMessage } from "../api/client";
import { endpoints } from "../api/endpoints";
import { useAuth } from "../context/AuthContext";

import {
    Button,
    Card,
    ErrorState,
    LoadingState,
    PageTitle,
} from "../components/UI";

type Row = Record<string, unknown>;

export default function Simulations() {
    const { profile } = useAuth();

    const isNetworkAdmin = profile?.role === "network_admin";
    const canSelectFacility = isNetworkAdmin || profile?.role === "demo_viewer";

    const [facilities, setFacilities] = useState<Row[]>([]);
    const [medicines, setMedicines] = useState<Row[]>([]);

    const [facilityId, setFacilityId] = useState(
        profile?.facility_id ?? ""
    );
    const [medicineId, setMedicineId] = useState("");

    const [scenarioName, setScenarioName] = useState("Demand scenario");
    const [scenarioType, setScenarioType] = useState("demand_surge");
    const [demandMultiplier, setDemandMultiplier] = useState(1.2);
    const [supplyAdjustment, setSupplyAdjustment] = useState(0);
    const [horizonDays, setHorizonDays] = useState(14);

    const [loadingOptions, setLoadingOptions] = useState(true);
    const [submitting, setSubmitting] = useState(false);
    const [error, setError] = useState("");
    const [result, setResult] = useState<unknown>(null);

    useEffect(() => {
        let active = true;

        async function loadOptions() {
            setLoadingOptions(true);
            setError("");

            try {
                const medicineRows = await getList(endpoints.medicines);

                if (active) {
                    setMedicines(medicineRows);

                    if (medicineRows.length > 0) {
                        setMedicineId((current) =>
                            current || String(medicineRows[0].id ?? "")
                        );
                    }
                }

                if (canSelectFacility) {
                    const facilityRows = await getList(endpoints.facilities);

                    if (active) {
                        setFacilities(facilityRows);

                        if (facilityRows.length > 0) {
                            setFacilityId((current) =>
                                current || String(facilityRows[0].id ?? "")
                            );
                        }
                    }
                } else if (active && profile?.facility_id) {
                    setFacilityId(profile.facility_id);
                }
            } catch (err) {
                if (active) setError(getErrorMessage(err));
            } finally {
                if (active) setLoadingOptions(false);
            }
        }

        loadOptions();

        return () => {
            active = false;
        };
    }, [canSelectFacility, isNetworkAdmin, profile?.facility_id]);

    async function runSimulation(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();

        if (!facilityId || !medicineId) {
            setError("Select a facility and medicine before running a simulation.");
            return;
        }

        setSubmitting(true);
        setError("");
        setResult(null);

        try {
            const response = await api.post(endpoints.simulations, {
                scenario_name: scenarioName,
                scenario_type: scenarioType,
                facility_id: facilityId,
                medicine_id: medicineId,
                demand_multiplier: demandMultiplier,
                supply_adjustment: supplyAdjustment,
                horizon_days: horizonDays,
                assumptions: {},
            });

            setResult(response.data);
        } catch (err) {
            setError(getErrorMessage(err));
        } finally {
            setSubmitting(false);
        }
    }

    if (loadingOptions) {
        return (
            <>
                <PageTitle
                    eyebrow="INTELLIGENCE"
                    title="Scenario simulations"
                    subtitle={profile?.role === "demo_viewer"
                        ? "Explore temporary what-if scenarios. Demo simulations are not saved."
                        : "Explore isolated what-if scenarios without changing live inventory."}
                />
                <Card>
                    <LoadingState />
                </Card>
            </>
        );
    }

    return (
        <>
            <PageTitle
                eyebrow="INTELLIGENCE"
                title="Scenario simulations"
                subtitle={profile?.role === "demo_viewer"
                        ? "Explore temporary what-if scenarios. Demo simulations are not saved."
                        : "Explore isolated what-if scenarios without changing live inventory."}
            />

            <Card>
                <form onSubmit={runSimulation} className="simulation-form">
                    <h3>Configure scenario</h3>

                    <label>
                        Scenario name
                        <input
                            value={scenarioName}
                            onChange={(event) => setScenarioName(event.target.value)}
                            required
                        />
                    </label>

                    <label>
                        Scenario type
                        <input
                            value={scenarioType}
                            onChange={(event) => setScenarioType(event.target.value)}
                            required
                        />
                    </label>

                    {canSelectFacility ? (
                        <label>
                            Facility
                            <select
                                value={facilityId}
                                onChange={(event) => setFacilityId(event.target.value)}
                                required
                            >
                                <option value="">Select facility</option>
                                {facilities.map((facility) => (
                                    <option
                                        key={String(facility.id)}
                                        value={String(facility.id)}
                                    >
                                        {String(facility.name ?? facility.id)}
                                    </option>
                                ))}
                            </select>
                        </label>
                    ) : (
                        <p>Assigned facility: {facilityId || "Not assigned"}</p>
                    )}

                    <label>
                        Medicine
                        <select
                            value={medicineId}
                            onChange={(event) => setMedicineId(event.target.value)}
                            required
                        >
                            <option value="">Select medicine</option>
                            {medicines.map((medicine) => (
                                <option
                                    key={String(medicine.id)}
                                    value={String(medicine.id)}
                                >
                                    {String(medicine.name ?? medicine.id)}
                                </option>
                            ))}
                        </select>
                    </label>

                    <label>
                        Demand multiplier
                        <input
                            type="number"
                            min="0"
                            step="0.1"
                            value={demandMultiplier}
                            onChange={(event) =>
                                setDemandMultiplier(Number(event.target.value))
                            }
                            required
                        />
                    </label>

                    <label>
                        Supply adjustment
                        <input
                            type="number"
                            step="1"
                            value={supplyAdjustment}
                            onChange={(event) =>
                                setSupplyAdjustment(Number(event.target.value))
                            }
                            required
                        />
                    </label>

                    <label>
                        Horizon (days)
                        <input
                            type="number"
                            min="1"
                            max="365"
                            value={horizonDays}
                            onChange={(event) =>
                                setHorizonDays(Number(event.target.value))
                            }
                            required
                        />
                    </label>

                    <Button disabled={submitting}>
                        {submitting ? "Running simulation..." : "Run simulation"}
                    </Button>
                </form>
            </Card>

            {error && (
                <Card>
                    <ErrorState
                        message={error}
                        onRetry={() => window.location.reload()}
                    />
                </Card>
            )}

            {result !== null && (
                <Card>
                    <h3>Simulation results</h3>
                    <pre className="simulation-result">
                        {JSON.stringify(result, null, 2)}
                    </pre>
                </Card>
            )}
        </>
    );
}
