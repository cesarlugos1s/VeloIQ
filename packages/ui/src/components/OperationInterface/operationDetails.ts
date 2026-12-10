/** Match the operations listed from a description with the details read for them. */
import type { DiscoveredOperation } from "./operationInterfaceTypes";

export const operationKey = (operation: DiscoveredOperation): string => `${operation.http_method || operation.method} ${operation.path}`;

/**
 * Return the listed operation with its inputs and output. The base address of the listed one is kept.
 * Throws when the details hold no such operation (the description could not be read there; the warnings say why).
 */
export function withDetails(listed: DiscoveredOperation, details: DiscoveredOperation[]): DiscoveredOperation {
    const found = details.find((operation) => operationKey(operation) === operationKey(listed));
    if (!found) {
        const translate = typeof window !== "undefined" ? (window as any)._ : undefined;
        const message = "This operation could not be read from the description.";
        throw new Error(`${typeof translate === "function" ? translate(message) : message} ${operationKey(listed)}`);
    }
    return { ...listed, ...found, base_url: listed.base_url };
}
