/**
 * The banner a page shows for an element drafted by Describe what you want that
 * has no form of its own (a dashboard cell, a saved view): what will be added,
 * and the button that saves it. Nothing is stored before the button is pressed.
 */
import React, { useState } from "react";
import { Alert, Button, message } from "antd";
import { translateText } from "../../components/DynamicResource/utils/i18n";

export interface DraftedElementBannerProps {
    /** What will be added, in one line. */
    description: string;
    /** Saves the drafted element. */
    onAdd: () => Promise<void>;
}

// spec: describe-a-personalization-in-the-personalization-console :: Screen types drafted from a description
export const DraftedElementBanner: React.FC<DraftedElementBannerProps> = ({ description, onAdd }) => {
    const [state, setState] = useState<"waiting" | "saving" | "added">("waiting");
    const add = async () => {
        setState("saving");
        try {
            await onAdd();
            setState("added");
        } catch {
            message.error(translateText("Save failed"));
            setState("waiting");
        }
    };
    return (
        <Alert
            type={state === "added" ? "success" : "info"} showIcon style={{ marginBottom: 6, padding: "2px 8px" }}
            message={`${translateText(state === "added" ? "Added" : "Drafted, not saved yet")}: ${description}`}
            action={state === "added" ? undefined : (
                <Button size="small" type="primary" loading={state === "saving"} onClick={add}>{translateText("Add")}</Button>
            )}
        />
    );
};
