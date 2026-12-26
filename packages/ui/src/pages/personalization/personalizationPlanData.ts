/** Describe what you want: the server's plan shapes, its calls and the draft a configuration page loads. */
import { useCallback, useEffect, useState } from "react";
import { useApiUrl } from "@refinedev/core";
import { useSearchParams } from "react-router-dom";
import { httpClient } from "../../providers/httpClient";

/** Query parameter that tells a configuration page which draft to load. */
export const PERSONALIZATION_DRAFT_PARAMETER = "personalizationDraft";

export interface PersonalizationPlanItem {
    id: number;
    number: number;
    element_type_label: string;
    title: string;
    instruction: string;
    needs: number[];
    state: "proposed" | "drafted" | "saved" | "removed";
    waiting: boolean;
    problems: string[];
}

export interface PersonalizationPlan {
    id: number;
    sentence: string;
    model_name: string | null;
    state: string;
    was_changed: boolean;
    missing_types: string[];
    nothing_fits_reason: string;
    items: PersonalizationPlanItem[];
    saved_count: number;
    total_count: number;
    incomplete: boolean;
    without_effect: { saved: string; missing: string }[];
}

export interface PersonalizationRollBackElement {
    title: string;
    reason: string;
    deleted?: boolean;
}

/** The address of the plan endpoints. */
export const usePersonalizationPlansUrl = (): string => `${useApiUrl()}/veloiq/personalization-plans`;

/** The administrator's unfinished plans and whether a language model is configured. */
export function usePersonalizationPlans() {
    const plansUrl = usePersonalizationPlansUrl();
    const [available, setAvailable] = useState<boolean | null>(null);
    const [plans, setPlans] = useState<PersonalizationPlan[]>([]);
    // A request that fails says nothing about the language model, so it is reported as what it is.
    const [loadingFailed, setLoadingFailed] = useState(false);
    const reload = useCallback(async () => {
        try {
            const response = await httpClient.get(plansUrl);
            setLoadingFailed(false);
            setAvailable(response.data.language_model_available);
            setPlans(response.data.plans);
        } catch {
            setLoadingFailed(true);
        }
    }, [plansUrl]);
    // A draft is saved in another tab, so the plans are read again when this one is looked at.
    useEffect(() => {
        void reload();
        window.addEventListener("focus", reload);
        return () => window.removeEventListener("focus", reload);
    }, [reload]);
    return { available, plans, reload, plansUrl, loadingFailed };
}

/**
 * The draft a configuration page was opened with, if any.
 *
 * `content` is what the page fills itself with; `reportSaved` tells the plan the key of the element
 * the administrator saved. Nothing is saved by loading a draft.
 */
// spec: describe-a-personalization-in-the-personalization-console :: Approval by saving
export function usePersonalizationDraft<Content = Record<string, unknown>>() {
    const plansUrl = usePersonalizationPlansUrl();
    const [searchParams] = useSearchParams();
    const itemId = searchParams.get(PERSONALIZATION_DRAFT_PARAMETER);
    const [draft, setDraft] = useState<{ title: string; content: Content } | null>(null);
    useEffect(() => {
        if (!itemId) return;
        httpClient.get(`${plansUrl}/items/${encodeURIComponent(itemId)}/draft`)
            .then((response) => setDraft(response.data))
            .catch(() => setDraft(null));
    }, [plansUrl, itemId]);
    const reportSaved = useCallback(async (elementKey: string | number) => {
        if (!itemId) return;
        await httpClient.post(`${plansUrl}/items/${encodeURIComponent(itemId)}/saved`, { element_key: String(elementKey) });
    }, [plansUrl, itemId]);
    return { isDraft: Boolean(itemId), title: draft?.title ?? "", content: draft?.content ?? null, reportSaved };
}
