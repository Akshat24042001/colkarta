import { Box, TextField, Typography } from "@mui/material";
import type { ReactNode } from "react";
import type { UserProfileFormValues } from "../types/user";

type UserDetailsFormProps = {
  mode: "view" | "edit";
  values: UserProfileFormValues;
  errors: Partial<Record<keyof UserProfileFormValues, string>>;
  originalValues: UserProfileFormValues | null;
  onChange: (field: keyof UserProfileFormValues, value: string) => void;
};

type FieldConfig = {
  label: string;
  name: keyof UserProfileFormValues;
  required?: boolean;
  type?: string;
  multiline?: boolean;
};

const accountFields: FieldConfig[] = [
  { label: "Full name", name: "full_name", required: true },
  { label: "Email address", name: "email", required: true, type: "email" },
  { label: "Job title", name: "job_title" },
  { label: "Phone number", name: "phone" },
];

const addressFields: FieldConfig[] = [
  { label: "Address line 1", name: "address_line1" },
  { label: "Address line 2", name: "address_line2" },
  { label: "City", name: "city" },
  { label: "State / Province", name: "state" },
  { label: "Postal code", name: "postal_code" },
  { label: "Country", name: "country" },
];

const preferencesFields: FieldConfig[] = [
  { label: "Profile image URL", name: "profile_image_url" },
];

const getFieldBackground = (
  field: keyof UserProfileFormValues,
  originalValues: UserProfileFormValues | null,
  values: UserProfileFormValues,
) => {
  if (!originalValues) {
    return undefined;
  }
  const original = originalValues[field] ?? "";
  const current = values[field] ?? "";
  return original !== current ? "rgba(79, 70, 229, 0.08)" : undefined;
};

const renderFields = (fields: FieldConfig[], props: UserDetailsFormProps) => {
  const { mode, values, errors, originalValues, onChange } = props;
  return fields.map((field) => (
    <TextField
      key={field.name}
      fullWidth
      label={field.label}
      value={values[field.name] ?? ""}
      onChange={(event) => onChange(field.name, event.target.value)}
      disabled={mode === "view"}
      required={Boolean(field.required)}
      type={field.type}
      multiline={field.multiline}
      minRows={field.multiline ? 3 : undefined}
      error={Boolean(errors[field.name])}
      helperText={errors[field.name]}
      sx={{
        "& .MuiOutlinedInput-input": {
          backgroundColor: getFieldBackground(field.name, originalValues, values),
        },
      }}
    />
  ));
};

const ResponsiveGrid = ({ children }: { children: ReactNode }) => (
  <Box
    sx={{
      display: "grid",
      gridTemplateColumns: { xs: "1fr", sm: "repeat(2, minmax(0, 1fr))" },
      gap: 2.5,
    }}
  >
    {children}
  </Box>
);

const UserDetailsForm = (props: UserDetailsFormProps) => {
  return (
    <>
      <section>
        <Typography variant="subtitle1" fontWeight={600} gutterBottom>
          Account
        </Typography>
        <ResponsiveGrid>{renderFields(accountFields, props)}</ResponsiveGrid>
      </section>

      <section style={{ marginTop: 24 }}>
        <Typography variant="subtitle1" fontWeight={600} gutterBottom>
          Address
        </Typography>
        <ResponsiveGrid>{renderFields(addressFields, props)}</ResponsiveGrid>
      </section>

      <section style={{ marginTop: 24 }}>
        <Typography variant="subtitle1" fontWeight={600} gutterBottom>
          Preferences
        </Typography>
        <ResponsiveGrid>{renderFields(preferencesFields, props)}</ResponsiveGrid>
      </section>
    </>
  );
};

export default UserDetailsForm;
