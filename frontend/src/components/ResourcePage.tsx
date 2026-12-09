
import { useCallback, useEffect, useState } from "react";
import { RefreshCw } from "lucide-react";

import { api, getErrorMessage } from "../api/client";
import { endpoints } from "../api/endpoints";
import { useAuth } from "../context/AuthContext";

import DataTable from "./DataTable";
import {
    Button,
    Card,
    ErrorState,
    LoadingState,
    PageTitle,
} from "./UI";

type Row = Record<string, unknown>;

interface ResourcePageProps {
    title: string;
    subtitle: string;
    endpoint: string;
    eyebrow?: string;
}

function extractRows(response: any): Row[] {
    const data = response?.data ?? response;

    if (Array.isArray(data)) return data;

    if (!data || typeof data !== "object") return [];

    const possibleKeys = [
        "items",
        "results",
        "data",
        "batches",
        "facilities",
        "medicines",
        "consumption",
        "forecasts",
        "alerts",
        "recommendations",
        "proposals",
        "suppliers",
        "orders",
    ];

    for (const key of possibleKeys) {
        if (Array.isArray(data[key])) {
            return data[key];
        }
    }

    return [];
}

function getRecordLabel(row: Row): string {
    return String(row.name ?? row.generic_name ?? row.id ?? "Unnamed");
}

export default function ResourcePage({
    title,
    subtitle,
    endpoint,
    eyebrow = "OPERATIONS",
}: ResourcePageProps) {
    const { profile } = useAuth();

    const [rows, setRows] = useState<Row[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    const [facilities, setFacilities] = useState<Row[]>([]);
    const [medicines, setMedicines] = useState<Row[]>([]);

    const [selectedFacility, setSelectedFacility] = useState("");
    const [selectedMedicine, setSelectedMedicine] = useState("");

    const [optionsLoading, setOptionsLoading] = useState(false);

    const role = profile?.role;
    const assignedFacility = profile?.facility_id;

    const isNetworkAdmin = role === "network_admin";
    const canSelectFacility = isNetworkAdmin || role === "demo_viewer";

    const requiresFacility = ([
        endpoints.inventory,
        endpoints.consumption,
        endpoints.forecasting,
        endpoints.expiry,
        endpoints.decision,
        endpoints.procurement,
    ] as readonly string[]).includes(endpoint);

    const requiresMedicine = ([
        endpoints.forecasting,
        endpoints.decision,
        endpoints.procurement,
    ] as readonly string[]).includes(endpoint);

    // Load facility and medicine options for network administrators.
    useEffect(() => {
        let active = true;

        async function loadOptions() {
            const shouldLoadFacilities = requiresFacility && canSelectFacility;
            const shouldLoadMedicines = requiresMedicine;

            if (!shouldLoadFacilities && !shouldLoadMedicines) return;

            setOptionsLoading(true);
            setError("");

            try {
                const [facilityResponse, medicineResponse] = await Promise.all([
                    shouldLoadFacilities
                        ? api.get(endpoints.facilities)
                        : Promise.resolve(null),

                    shouldLoadMedicines
                        ? api.get(endpoints.medicines)
                        : Promise.resolve(null),
                ]);

                if (!active) return;

                if (facilityResponse) {
                    const list = extractRows(facilityResponse);

                    setFacilities(list);

                    setSelectedFacility((current) => {
                        if (current && list.some(
                            (item) => String(item.id) === current
                        )) {
                            return current;
                        }

                        return String(list[0]?.id ?? "");
                    });
                }

                if (medicineResponse) {
                    const list = extractRows(medicineResponse);

                    setMedicines(list);

                    setSelectedMedicine((current) => {
                        if (current && list.some(
                            (item) => String(item.id) === current
                        )) {
                            return current;
                        }

                        return String(list[0]?.id ?? "");
                    });
                }
            } catch (err) {
                if (active) {
                    setError(getErrorMessage(err));
                }
            } finally {
                if (active) {
                    setOptionsLoading(false);
                }
            }
        }

        loadOptions();

        return () => {
            active = false;
        };
    }, [requiresFacility, requiresMedicine, canSelectFacility]);

    // Load resource data with the query parameters required by the backend.
    const load = useCallback(async () => {
        setLoading(true);
        setError("");

        try {
            const params: Record<string, string | number> = {};

            if (requiresFacility) {
                const facilityId = canSelectFacility
                    ? selectedFacility
                    : assignedFacility;

                if (!facilityId) {
                    throw new Error(
                        "No facility selected or assigned to this account."
                    );
                }

                params.facility_id = facilityId;
            }

            if (requiresMedicine) {
                if (!selectedMedicine) {
                    throw new Error("Please select a medicine.");
                }

                params.medicine_id = selectedMedicine;
            }

            if (endpoint === endpoints.forecasting) {
                params.horizon_days = 14;
            }

            if (endpoint === endpoints.procurement) {
                params.lead_days = 7;
            }

            const response = await api.get(endpoint, { params });

            setRows(extractRows(response));
        } catch (err) {
            setRows([]);
            setError(getErrorMessage(err));
        } finally {
            setLoading(false);
        }
    }, [
        endpoint,
        requiresFacility,
        requiresMedicine,
        canSelectFacility,
        selectedFacility,
        selectedMedicine,
        assignedFacility,
    ]);

    useEffect(() => {
        if (optionsLoading) return;

        if (requiresFacility && canSelectFacility && !selectedFacility) return;
        if (requiresFacility && !canSelectFacility && !assignedFacility) {
            setRows([]);
            setError("Your account does not have an assigned facility.");
            setLoading(false);
            return;
        }

        if (requiresMedicine && !selectedMedicine) return;

        load();
    }, [
        load,
        optionsLoading,
        requiresFacility,
        requiresMedicine,
        canSelectFacility,
        selectedFacility,
        selectedMedicine,
        assignedFacility,
    ]);

    return (
        <>
            <PageTitle
                eyebrow={eyebrow}
                title={title}
                subtitle={subtitle}
                action={
                    <Button
                        variant="secondary"
                        onClick={load}
                        disabled={loading || optionsLoading}
                    >
                        <RefreshCw size={15} />
                        Refresh
                    </Button>
                }
            />

            {(requiresFacility && canSelectFacility) && (
                <Card>
                    <div className="filter-field">
                        <label htmlFor="facility-selector">
                            Select facility
                        </label>

                        <select
                            id="facility-selector"
                            value={selectedFacility}
                            onChange={(event) =>
                                setSelectedFacility(event.target.value)
                            }
                            disabled={optionsLoading}
                        >
                            <option value="">Select a facility</option>

                            {facilities.map((facility) => (
                                <option
                                    key={String(facility.id)}
                                    value={String(facility.id)}
                                >
                                    {getRecordLabel(facility)}
                                </option>
                            ))}
                        </select>
                    </div>
                </Card>
            )}

            {requiresMedicine && (
                <Card>
                    <div className="filter-field">
                        <label htmlFor="medicine-selector">
                            Select medicine
                        </label>

                        <select
                            id="medicine-selector"
                            value={selectedMedicine}
                            onChange={(event) =>
                                setSelectedMedicine(event.target.value)
                            }
                            disabled={optionsLoading}
                        >
                            <option value="">Select a medicine</option>

                            {medicines.map((medicine) => (
                                <option
                                    key={String(medicine.id)}
                                    value={String(medicine.id)}
                                >
                                    {getRecordLabel(medicine)}
                                </option>
                            ))}
                        </select>
                    </div>
                </Card>
            )}

            <Card>
                {loading || optionsLoading ? (
                    <LoadingState />
                ) : error ? (
                    <ErrorState message={error} onRetry={load} />
                ) : (
                    <DataTable rows={rows} />
                )}
            </Card>
        </>
    );
}
