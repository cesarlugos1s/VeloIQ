/** The cause-effect map of the chosen model or module; clicking an element type node opens its list. */
import React, { useEffect, useRef, useState } from "react";
import { Spin } from "antd";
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
export const PersonalizationMapView: React.FC<{
    choice: PersonalizationScopeChoice; title: string; onOpenType: (elementTypeKey: string) => void;
}> = ({ choice, title, onOpenType }) => {
    const apiUrl = useApiUrl();
    const [chart, setChart] = useState<{ html: string; width?: number; nodes: { element_type_key: string | null }[] } | null>(null);
    const containerRef = useRef<HTMLDivElement>(null);
    // The click handler is bound once per chart, so it reads the page's latest callback from here.
    const openType = useRef(onOpenType);
    openType.current = onOpenType;

    useEffect(() => {
        const params: Record<string, string> = { title };
        if (choice.model) params.model = choice.model;
        else if (choice.module) params.module = choice.module;
        void httpClient
            .get(`${apiUrl}/veloiq/personalization-console/map`, { params })
            .then((response) => setChart(response.data))
            .catch(() => setChart({ html: "", nodes: [] }));
    }, [apiUrl, choice.model, choice.module, title]);

    // spec: map-personalizations-of-a-model-or-module :: An element type opens its list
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
                if (typeKey) openType.current(typeKey);
            });
        }, CHART_LOOKUP_INTERVAL_MS);
        return () => window.clearInterval(timer);
    }, [chart]);

    if (!chart) return <Spin />;
    // spec: group-personalization-element-types-by-module-group :: Readable spacing on the map
    return (
        <div ref={containerRef} style={{ overflowX: "auto" }}>
            <div style={{ width: chart.width, margin: "0 auto" }}>
                <InlinePlotlyHtml html={chart.html} scaleToFit={false} />
            </div>
        </div>
    );
};
