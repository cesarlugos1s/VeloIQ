/** The cause-effect map of the chosen model or module; clicking a type node shows its elements. */
import React, { useEffect, useRef, useState } from "react";
import { Empty, Spin } from "antd";
import { useApiUrl } from "@refinedev/core";
import { InlinePlotlyHtml } from "../../components/InlinePlotlyHtml";
import { httpClient } from "../../providers/httpClient";
import { translate, type PersonalizationScopeChoice } from "./personalizationConsoleData";

/** How often, and how many times, to look for the chart while Plotly is still drawing it. */
const CHART_LOOKUP_INTERVAL_MS = 200;
const CHART_LOOKUP_ATTEMPTS = 50;
/** The chart's traces are the edges, then the nodes. */
const NODE_TRACE_NUMBER = 1;

// spec: map-personalizations-of-a-model-or-module :: Personalization map
export const PersonalizationMapView: React.FC<{ choice: PersonalizationScopeChoice; title: string }> = ({ choice, title }) => {
    const apiUrl = useApiUrl();
    const [expandedTypeKeys, setExpandedTypeKeys] = useState<string[]>([]);
    const [chart, setChart] = useState<{ html: string; nodes: { element_type_key: string | null }[] } | null>(null);
    const containerRef = useRef<HTMLDivElement>(null);
    const hasSubject = Boolean(choice.model || choice.module);

    useEffect(() => { setExpandedTypeKeys([]); }, [choice.model, choice.module]);

    useEffect(() => {
        if (!hasSubject) return;
        const params: Record<string, string> = { title, expanded: expandedTypeKeys.join(",") };
        if (choice.model) params.model = choice.model;
        else if (choice.module) params.module = choice.module;
        void httpClient
            .get(`${apiUrl}/veloiq/personalization-console/map`, { params })
            .then((response) => setChart(response.data))
            .catch(() => setChart({ html: "", nodes: [] }));
    }, [apiUrl, hasSubject, choice.model, choice.module, title, expandedTypeKeys]);

    // spec: map-personalizations-of-a-model-or-module :: Individual elements
    useEffect(() => {
        if (!chart?.html) return;
        let attempts = 0;
        const timer = window.setInterval(() => {
            const graph = containerRef.current?.querySelector(".js-plotly-plot") as any;
            attempts += 1;
            if (!graph?.on) {
                if (attempts >= CHART_LOOKUP_ATTEMPTS) window.clearInterval(timer);
                return;
            }
            window.clearInterval(timer);
            graph.on("plotly_click", (event: any) => {
                const point = event?.points?.[0];
                if (point?.curveNumber !== NODE_TRACE_NUMBER) return;
                const typeKey = chart.nodes[point.pointNumber]?.element_type_key;
                if (!typeKey) return;
                setExpandedTypeKeys((current) =>
                    current.includes(typeKey) ? current.filter((key) => key !== typeKey) : [...current, typeKey]);
            });
        }, CHART_LOOKUP_INTERVAL_MS);
        return () => window.clearInterval(timer);
    }, [chart]);

    if (!hasSubject) return <Empty description={translate("Choose a model or a module to see its map.")} />;
    if (!chart) return <Spin />;
    return (
        <div ref={containerRef}>
            <InlinePlotlyHtml html={chart.html} scaleToFit={false} />
        </div>
    );
};
