import { describe, expect, it, vi } from "vitest";
import { buildStatsCounts } from "./statistics";

// The module reads the translation function from the window when it is loaded.
vi.hoisted(() => {
    (globalThis as any).window ??= {};
});

const countsOf = (values: number) => new Map(Array.from({ length: values }, (_, index) => [`v${index}`, index === 7 ? 5 : 1]));

describe("buildStatsCounts", () => {
    it("lists every value below 20 different values, the highest count first", () => {
        const rows = buildStatsCounts(countsOf(19));
        expect(rows).toHaveLength(19);
        expect(rows[0]).toEqual({ value: "v7", count: 5 });
    });

    it("lists the 4 most frequent values and Others from 20 different values", () => {
        const rows = buildStatsCounts(countsOf(20));
        expect(rows).toHaveLength(5);
        expect(rows[4]).toEqual({ value: "Others", count: 16, isOthers: true });
    });

    it("adds the records the server did not send to Others", () => {
        const rows = buildStatsCounts(countsOf(4), 300);
        expect(rows).toHaveLength(5);
        expect(rows[4]).toEqual({ value: "Others", count: 300, isOthers: true });
    });
});
