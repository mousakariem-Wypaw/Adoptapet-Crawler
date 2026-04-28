"use client";
import { useState, useEffect } from "react";
import { Organization } from "@/types";
import { X, Save } from "lucide-react";
import { orgApi } from "@/lib/api";
import toast from "react-hot-toast";

const FIELDS: { key: keyof Organization; label: string; type?: string; span?: boolean }[] = [
  { key: "Name", label: "Organization Name", span: true },
  { key: "Email", label: "Email", type: "email" },
  { key: "Phone", label: "Phone" },
  { key: "Website", label: "Website", type: "url" },
  { key: "Contact Person", label: "Contact Person" },
  { key: "Organization Type", label: "Organization Type" },
  { key: "Pet Types", label: "Pet Types" },
  { key: "Address", label: "Address", span: true },
  { key: "City", label: "City" },
  { key: "State", label: "State" },
  { key: "Postal Code", label: "Postal Code" },
  { key: "Country", label: "Country" },
  { key: "Facebook", label: "Facebook URL" },
  { key: "Instagram", label: "Instagram URL" },
  { key: "Twitter", label: "Twitter URL" },
  { key: "Status", label: "Status" },
  { key: "Description", label: "Description", span: true },
  { key: "Notes", label: "Notes", span: true },
];

interface Props {
  org?: Organization | null;
  onClose: () => void;
  onSaved: () => void;
}

export function OrgModal({ org, onClose, onSaved }: Props) {
  const isEdit = !!org?.ID;
  const [form, setForm] = useState<Partial<Organization>>(org || { Country: "US", Status: "Active" });
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    setForm(org || { Country: "US", Status: "Active" });
  }, [org]);

  const set = (key: keyof Organization, val: string) =>
    setForm((p) => ({ ...p, [key]: val }));

  const handleSave = async () => {
    if (!form.Name) return toast.error("Name is required");
    setSaving(true);
    try {
      const payload: Record<string, unknown> = {};
      FIELDS.forEach(({ key }) => {
        payload[key.replace(/ /g, "_")] = form[key] || "";
      });
      if (isEdit && org?.ID) {
        await orgApi.update(org.ID, payload);
        toast.success("Updated!");
      } else {
        await orgApi.create(payload);
        toast.success("Created!");
      }
      onSaved();
      onClose();
    } catch {
      toast.error("Save failed");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
      <div className="bg-slate-900 border border-slate-700 rounded-2xl w-full max-w-3xl max-h-[90vh] flex flex-col shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between p-5 border-b border-slate-800">
          <h2 className="text-lg font-bold text-white">
            {isEdit ? `Edit: ${org?.Name}` : "Add Organization"}
          </h2>
          <button onClick={onClose} className="text-slate-400 hover:text-white transition-colors">
            <X size={20} />
          </button>
        </div>

        {/* Body */}
        <div className="overflow-y-auto p-5 flex-1">
          <div className="grid grid-cols-2 gap-4">
            {FIELDS.map(({ key, label, type, span }) => (
              <div key={key} className={span ? "col-span-2" : ""}>
                <label className="label">{label}</label>
                {key === "Description" || key === "Notes" ? (
                  <textarea
                    rows={3}
                    className="input resize-none"
                    value={(form[key] as string) || ""}
                    onChange={(e) => set(key, e.target.value)}
                  />
                ) : (
                  <input
                    type={type || "text"}
                    className="input"
                    value={(form[key] as string) || ""}
                    onChange={(e) => set(key, e.target.value)}
                  />
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Footer */}
        <div className="flex justify-end gap-3 p-5 border-t border-slate-800">
          <button className="btn-ghost" onClick={onClose}>Cancel</button>
          <button className="btn-primary" onClick={handleSave} disabled={saving}>
            <Save size={14} />
            {saving ? "Saving..." : "Save"}
          </button>
        </div>
      </div>
    </div>
  );
}
