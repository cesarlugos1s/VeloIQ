/**
 * Collapsible side panels for tool and builder pages (shared by the framework's extension packages).
 *
 * A collapsed panel leaves a narrow column: an expand arrow and the panel's name written
 * vertically. Whether a panel is collapsed is remembered in the browser.
 */
import React, { useRef, useState } from "react";
import { Button, Tooltip, Typography } from "antd";
import { DoubleLeftOutlined, DoubleRightOutlined, DownOutlined, UpOutlined } from "@ant-design/icons";

// Resolved when called (not when the file loads), so the host's translations are always the current ones.
const _ = (text: string): string => {
    const translate = (window as any)._;
    return typeof translate === "function" ? (translate(text) as string) : text;
};

const { Text } = Typography;

export const COLLAPSED_SPINE_WIDTH = 34;

/** The column a collapsed side panel leaves: an expand button and the panel's name written vertically. */
export const CollapsedSpine: React.FC<{ title: string; side: "left" | "right"; token: any; onExpand: () => void }> =
    ({ title, side, token, onExpand }) => (
        <Tooltip title={`${_("Expand")}: ${title}`} placement={side === "left" ? "right" : "left"}>
            <div onClick={onExpand} role="button" style={{
                width: COLLAPSED_SPINE_WIDTH, flexShrink: 0, cursor: "pointer", display: "flex", flexDirection: "column",
                alignItems: "center", gap: 10, padding: "10px 0", background: token.colorBgContainer,
                borderRight: side === "left" ? `1px solid ${token.colorBorderSecondary}` : undefined,
                borderLeft: side === "right" ? `1px solid ${token.colorBorderSecondary}` : undefined,
            }}>
                {side === "left" ? <DoubleRightOutlined /> : <DoubleLeftOutlined />}
                <Text strong className="jm-panel-title" style={{ writingMode: "vertical-rl", whiteSpace: "nowrap", fontSize: 12 }}>{title}</Text>
            </div>
        </Tooltip>
    );

/** The bar above a section stacked vertically with another: its name and a button that minimizes it to just this bar. */
export const SectionBar: React.FC<{ title: string; minimized: boolean; token: any; onToggle: () => void }> =
    ({ title, minimized, token, onToggle }) => (
        <Tooltip title={minimized ? `${_("Expand")}: ${title}` : `${_("Minimize")}: ${title}`}>
            <div onClick={onToggle} role="button" style={{
                display: "flex", alignItems: "center", gap: 8, padding: "3px 12px", cursor: "pointer", flexShrink: 0,
                background: token.colorBgContainer, borderTop: `1px solid ${token.colorBorderSecondary}`,
                borderBottom: `1px solid ${token.colorBorderSecondary}`,
            }}>
                {minimized ? <DownOutlined style={{ fontSize: 11 }} /> : <UpOutlined style={{ fontSize: 11 }} />}
                <Text strong className="jm-panel-title" style={{ fontSize: 12 }}>{title}</Text>
            </div>
        </Tooltip>
    );

/** A true/false setting kept in the browser, so a collapsed panel stays collapsed. */
export function useRememberedFlag(storageKey: string): [boolean, (value: boolean) => void] {
    const [flag, setFlag] = useState<boolean>(() => {
        try { return localStorage.getItem(storageKey) === "1"; } catch { return false; }
    });
    const update = (value: boolean) => {
        setFlag(value);
        try { localStorage.setItem(storageKey, value ? "1" : "0"); } catch { /* the choice just is not remembered */ }
    };
    return [flag, update];
}

/** The width a resizable side panel starts with and the limits it is dragged between, in pixels. */
export const DEFAULT_SIDE_PANEL_WIDTH = 280;
export const MINIMUM_SIDE_PANEL_WIDTH = 180;
export const MAXIMUM_SIDE_PANEL_WIDTH = 640;
/** How far one press of an arrow key moves the resize handle. */
const SIDE_PANEL_KEYBOARD_STEP = 16;
const RESIZE_HANDLE_WIDTH = 6;

// spec: resize-collapsible-side-panels :: Resizable shared side panel
/** A side panel's width, kept in the browser and always within its limits. */
export function useRememberedPanelWidth(storageKey: string | undefined, initialWidth: number,
    minimumWidth: number, maximumWidth: number): [number, (width: number) => void] {
    const withinLimits = (width: number) => Math.min(maximumWidth, Math.max(minimumWidth, Math.round(width)));
    const [width, setWidth] = useState<number>(() => {
        let remembered = NaN;
        try { remembered = Number.parseInt(localStorage.getItem(storageKey ?? "") ?? "", 10); } catch { /* not remembered */ }
        return withinLimits(Number.isNaN(remembered) ? initialWidth : remembered);
    });
    const update = (nextWidth: number) => {
        const limited = withinLimits(nextWidth);
        setWidth(limited);
        if (!storageKey) return;
        try { localStorage.setItem(storageKey, String(limited)); } catch { /* the choice just is not remembered */ }
    };
    return [width, update];
}

// spec: resize-collapsible-side-panels :: Keyboard resizing
/** The inner edge of a resizable side panel: dragged with the pointer or moved with the arrow, Home and End keys. */
export const SidePanelResizeHandle: React.FC<{
    title: string; side: "left" | "right"; token: any; width: number; minimumWidth: number; maximumWidth: number;
    onWidthChange: (width: number) => void;
}> = ({ title, side, token, width, minimumWidth, maximumWidth, onWidthChange }) => {
    const dragStart = useRef<{ pointerX: number; width: number } | null>(null);
    const [active, setActive] = useState(false);
    // A left panel grows as its edge moves right; a right panel as it moves left.
    const growthDirection = side === "left" ? 1 : -1;
    return (
        <div
            role="separator" aria-orientation="vertical" tabIndex={0} aria-label={`${_("Resize")}: ${title}`}
            aria-valuenow={width} aria-valuemin={minimumWidth} aria-valuemax={maximumWidth}
            onPointerDown={(event) => {
                event.preventDefault();
                event.currentTarget.setPointerCapture?.(event.pointerId);
                dragStart.current = { pointerX: event.clientX, width };
                setActive(true);
            }}
            onPointerMove={(event) => {
                if (!dragStart.current) return;
                onWidthChange(dragStart.current.width + growthDirection * (event.clientX - dragStart.current.pointerX));
            }}
            onPointerUp={() => { dragStart.current = null; setActive(false); }}
            onPointerCancel={() => { dragStart.current = null; setActive(false); }}
            onFocus={() => setActive(true)}
            onBlur={() => setActive(false)}
            onKeyDown={(event) => {
                const widthByKey: Record<string, number> = {
                    ArrowRight: width + growthDirection * SIDE_PANEL_KEYBOARD_STEP,
                    ArrowLeft: width - growthDirection * SIDE_PANEL_KEYBOARD_STEP,
                    Home: minimumWidth,
                    End: maximumWidth,
                };
                if (!(event.key in widthByKey)) return;
                event.preventDefault();
                onWidthChange(widthByKey[event.key]);
            }}
            style={{
                width: RESIZE_HANDLE_WIDTH, flexShrink: 0, cursor: "col-resize", touchAction: "none", outline: "none",
                display: "flex", justifyContent: "center",
            }}
        >
            <div style={{ width: active ? 3 : 1, background: active ? token.colorPrimary : token.colorBorderSecondary }} />
        </div>
    );
};

/** A thin box that groups related buttons or status indicators, so it takes as little room as possible. */
export const COMPACT_GROUP_PADDING = "2px 6px";

/**
 * A side panel that can be collapsed to a narrow column showing its name vertically.
 * Pass `fill` for a panel that takes the remaining width instead of a fixed one, or `resizable`
 * for one the user drags wider or narrower (its `width` is then the starting width in pixels).
 */
// spec: resize-collapsible-side-panels :: Collapse and resize together
// spec: resize-collapsible-side-panels :: Existing pages unchanged
export const CollapsibleSidePanel: React.FC<{
    title: string; side: "left" | "right"; token: any; collapsed: boolean; onCollapsedChange: (collapsed: boolean) => void;
    width?: number | string; fill?: boolean; padding?: number; children: React.ReactNode;
    resizable?: boolean; minimumWidth?: number; maximumWidth?: number; widthStorageKey?: string;
}> = ({ title, side, token, collapsed, onCollapsedChange, width, fill, padding = 8, children,
    resizable = false, minimumWidth = MINIMUM_SIDE_PANEL_WIDTH, maximumWidth = MAXIMUM_SIDE_PANEL_WIDTH, widthStorageKey }) => {
    const [resizedWidth, setResizedWidth] = useRememberedPanelWidth(resizable ? widthStorageKey : undefined,
        typeof width === "number" ? width : DEFAULT_SIDE_PANEL_WIDTH, minimumWidth, maximumWidth);
    if (collapsed) return <CollapsedSpine title={title} side={side} token={token} onExpand={() => onCollapsedChange(false)} />;
    const showResizeHandle = resizable && !fill;
    // The resize handle draws the inner edge of a resizable panel.
    const drawsOwnBorder = !fill && !showResizeHandle;
    const panel = (
        <div style={{
            ...(fill ? { flex: 1, minWidth: 0 } : { width: showResizeHandle ? resizedWidth : width, flexShrink: 0 }),
            display: "flex", flexDirection: "column", background: token.colorBgContainer, overflow: "auto",
            borderRight: side === "left" && drawsOwnBorder ? `1px solid ${token.colorBorderSecondary}` : undefined,
            borderLeft: side === "right" && drawsOwnBorder ? `1px solid ${token.colorBorderSecondary}` : undefined,
        }}>
            <div className="jm-panel-header" style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "2px 4px 2px 8px", borderBottom: `1px solid ${token.colorBorderSecondary}` }}>
                <span className="jm-panel-title" style={{ fontWeight: 500 }}>{title}</span>
                <Tooltip title={`${_("Collapse")}: ${title}`}>
                    <Button type="text" size="small" icon={side === "left" ? <DoubleLeftOutlined /> : <DoubleRightOutlined />}
                        onClick={() => onCollapsedChange(true)} />
                </Tooltip>
            </div>
            <div style={{ padding, flex: 1, minHeight: 0, overflow: "auto" }}>{children}</div>
        </div>
    );
    if (!showResizeHandle) return panel;
    const handle = (
        <SidePanelResizeHandle title={title} side={side} token={token} width={resizedWidth} minimumWidth={minimumWidth}
            maximumWidth={maximumWidth} onWidthChange={setResizedWidth} />
    );
    return <>{side === "right" && handle}{panel}{side === "left" && handle}</>;
};
