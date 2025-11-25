import CloseIcon from "@mui/icons-material/Close";
import EditOutlinedIcon from "@mui/icons-material/EditOutlined";
import SaveOutlinedIcon from "@mui/icons-material/SaveOutlined";
import ShieldOutlinedIcon from "@mui/icons-material/ShieldOutlined";
import {
  Alert,
  Avatar,
  Box,
  Button,
  Chip,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Divider,
  FormControlLabel,
  IconButton,
  Snackbar,
  Stack,
  Switch,
  Tooltip,
  Typography,
} from "@mui/material";
import dayjs from "dayjs";
import { useEffect, useMemo, useState } from "react";
import UserDetailsForm from "./UserDetailsForm";
import { PROFILE_EDITABLE_FIELDS } from "../types/user";
import type {
  UserProfile,
  UserProfileFormValues,
  UserProfileUpdatePayload,
} from "../types/user";
import {
  fetchCurrentUserProfile,
  updateCurrentUserProfile,
} from "../services/userService";

type ProfileDialogProps = {
  open: boolean;
  onClose: () => void;
};

type SnackbarState = {
  open: boolean;
  message: string;
  severity: "success" | "error" | "info";
};

const emptyFormValues = PROFILE_EDITABLE_FIELDS.reduce((acc, key) => {
  acc[key] = "";
  return acc;
}, {} as UserProfileFormValues);

const mapProfileToFormValues = (profile: UserProfile): UserProfileFormValues => {
  return PROFILE_EDITABLE_FIELDS.reduce((acc, key) => {
    acc[key] = (profile[key] as string | null) ?? "";
    return acc;
  }, {} as UserProfileFormValues);
};

const validateForm = (values: UserProfileFormValues) => {
  const errors: Partial<Record<keyof UserProfileFormValues, string>> = {};
  if (!values.full_name || !values.full_name.trim()) {
    errors.full_name = "Full name is required";
  }
  if (!values.email || !values.email.trim()) {
    errors.email = "Email is required";
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(values.email)) {
    errors.email = "Enter a valid email";
  }
  return errors;
};

const buildPayload = (
  profile: UserProfile,
  values: UserProfileFormValues,
): UserProfileUpdatePayload => {
  const payload: UserProfileUpdatePayload = {};
  PROFILE_EDITABLE_FIELDS.forEach((field) => {
    const previous = (profile[field] as string | null) ?? "";
    const currentRaw = values[field] ?? "";
    const current = currentRaw === "" ? "" : currentRaw;
    if (previous !== current) {
      payload[field] = current.trim() === "" ? null : current.trim();
    }
  });
  return payload;
};

const ProfileDialog = ({ open, onClose }: ProfileDialogProps) => {
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [formValues, setFormValues] = useState<UserProfileFormValues>(
    emptyFormValues,
  );
  const [mode, setMode] = useState<"view" | "edit">("view");
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [errors, setErrors] = useState<
    Partial<Record<keyof UserProfileFormValues, string>>
  >({});
  const [snackbar, setSnackbar] = useState<SnackbarState>({
    open: false,
    message: "",
    severity: "success",
  });
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [pendingPayload, setPendingPayload] =
    useState<UserProfileUpdatePayload | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);

  const isDirty = useMemo(() => {
    if (!profile) {
      return false;
    }
    return PROFILE_EDITABLE_FIELDS.some((field) => {
      const previous = (profile[field] as string | null) ?? "";
      const current = formValues[field] ?? "";
      return previous !== current;
    });
  }, [formValues, profile]);

  useEffect(() => {
    if (!open) {
      return;
    }
    setMode("view");
    setErrors({});
    setApiError(null);
    setLoading(true);
    fetchCurrentUserProfile()
      .then((data) => {
        setProfile(data);
        setFormValues(mapProfileToFormValues(data));
      })
      .catch(() => {
        setApiError("We could not load your profile. Please try again.");
      })
      .finally(() => {
        setLoading(false);
      });
  }, [open]);

  const handleClose = () => {
    setMode("view");
    setErrors({});
    setPendingPayload(null);
    setConfirmOpen(false);
    onClose();
  };

  const handleFieldChange = (field: keyof UserProfileFormValues, value: string) => {
    setFormValues((prev) => ({ ...prev, [field]: value }));
    if (errors[field]) {
      setErrors((prev) => ({ ...prev, [field]: undefined }));
    }
  };

  const handleToggleMode = () => {
    if (mode === "edit") {
      setMode("view");
      if (profile) {
        setFormValues(mapProfileToFormValues(profile));
        setErrors({});
      }
    } else {
      setMode("edit");
    }
  };

  const handleSaveRequest = () => {
    const validationErrors = validateForm(formValues);
    setErrors(validationErrors);
    if (Object.keys(validationErrors).length > 0 || !profile) {
      return;
    }
    const payload = buildPayload(profile, formValues);
    if (Object.keys(payload).length === 0) {
      setSnackbar({
        open: true,
        severity: "info",
        message: "No changes to save.",
      });
      return;
    }
    setPendingPayload(payload);
    setConfirmOpen(true);
  };

  const handleConfirmSave = async () => {
    if (!pendingPayload) {
      setConfirmOpen(false);
      return;
    }
    setSaving(true);
    try {
      const updated = await updateCurrentUserProfile(pendingPayload);
      setProfile(updated);
      setFormValues(mapProfileToFormValues(updated));
      setMode("view");
      setSnackbar({
        open: true,
        severity: "success",
        message: "Profile updated successfully.",
      });
      setConfirmOpen(false);
    } catch (error: unknown) {
      const message =
        (error as { response?: { data?: { detail?: string } } })?.response?.data
          ?.detail ?? "Unable to save changes right now.";
      setSnackbar({
        open: true,
        severity: "error",
        message,
      });
    } finally {
      setSaving(false);
    }
  };

  const profileName =
    profile?.full_name ||
    (profile?.email ? profile.email.split("@")[0] : "Profile");

  return (
    <>
      <Dialog open={open} onClose={handleClose} maxWidth="md" fullWidth>
        <DialogTitle sx={{ pb: 0 }}>
          <Stack direction="row" spacing={2} alignItems="center">
            <Avatar
              src={formValues.profile_image_url ?? undefined}
              alt={profileName}
              sx={{ width: 64, height: 64 }}
            >
              {profileName?.[0]?.toUpperCase()}
            </Avatar>
            <Box>
              <Typography variant="h6" fontWeight={700}>
                {profileName}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {profile?.role ?? "—"} ·{" "}
                {profile?.company?.name || "Stand-alone account"}
              </Typography>
              {profile && (
                <Typography variant="caption" color="text.secondary">
                  Member since {dayjs(profile.created_at).format("MMM D, YYYY")}
                </Typography>
              )}
            </Box>
            <Box sx={{ flexGrow: 1 }} />
            <Tooltip title="Close">
              <IconButton onClick={handleClose}>
                <CloseIcon />
              </IconButton>
            </Tooltip>
          </Stack>
        </DialogTitle>
        <DialogContent dividers sx={{ pt: 3 }}>
          {loading ? (
            <Box
              sx={{
                py: 8,
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                gap: 2,
              }}
            >
              <CircularProgress color="secondary" />
              <Typography variant="body2" color="text.secondary">
                Fetching the latest profile...
              </Typography>
            </Box>
          ) : apiError ? (
            <Alert severity="error">{apiError}</Alert>
          ) : profile ? (
            <>
              <Stack
                direction={{ xs: "column", md: "row" }}
                spacing={2}
                alignItems={{ xs: "flex-start", md: "center" }}
                justifyContent="space-between"
                sx={{ mb: 3 }}
              >
                <Stack direction="row" spacing={1} flexWrap="wrap">
                  <Chip
                    icon={<ShieldOutlinedIcon fontSize="small" />}
                    label={profile.role}
                    color="secondary"
                    variant="outlined"
                  />
                  <Chip
                    label={`Credits: ${profile.user_credits_balance}`}
                    color="primary"
                    variant="outlined"
                  />
                  {profile.company?.name && (
                    <Chip
                      label={profile.company.name}
                      variant="outlined"
                      color="default"
                    />
                  )}
                </Stack>
                <FormControlLabel
                  control={
                    <Switch
                      color="secondary"
                      checked={mode === "edit"}
                      onChange={handleToggleMode}
                    />
                  }
                  label={mode === "edit" ? "Edit mode" : "View mode"}
                />
              </Stack>
              <UserDetailsForm
                mode={mode}
                values={formValues}
                errors={errors}
                originalValues={profile ? mapProfileToFormValues(profile) : null}
                onChange={handleFieldChange}
              />
              <Divider sx={{ my: 3 }} />
              <Alert severity="info">
                Changes are saved to your secure company workspace. Edited fields
                are highlighted until you save them.
              </Alert>
            </>
          ) : (
            <Alert severity="info">Sign in to view your profile.</Alert>
          )}
        </DialogContent>
        <DialogActions sx={{ px: 3, pt: 2 }}>
          <Button variant="text" onClick={handleClose}>
            Cancel
          </Button>
          {mode === "edit" && (
            <Button
              startIcon={
                saving ? <CircularProgress size={18} color="inherit" /> : <SaveOutlinedIcon />
              }
              onClick={handleSaveRequest}
              disabled={saving || !isDirty}
            >
              Save changes
            </Button>
          )}
        </DialogActions>
      </Dialog>

      <Dialog open={confirmOpen} onClose={() => setConfirmOpen(false)}>
        <DialogTitle>Confirm updates</DialogTitle>
        <DialogContent dividers>
          <Typography variant="body2" color="text.secondary">
            You&apos;re about to update your profile. This action will overwrite the
            existing details. Continue?
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button variant="text" onClick={() => setConfirmOpen(false)}>
            Go back
          </Button>
          <Button
            color="secondary"
            startIcon={
              saving ? <CircularProgress size={18} color="inherit" /> : <EditOutlinedIcon />
            }
            onClick={handleConfirmSave}
            disabled={saving}
          >
            Confirm &amp; save
          </Button>
        </DialogActions>
      </Dialog>

      <Snackbar
        open={snackbar.open}
        autoHideDuration={4000}
        onClose={() => setSnackbar((prev) => ({ ...prev, open: false }))}
        anchorOrigin={{ vertical: "bottom", horizontal: "center" }}
      >
        <Alert
          onClose={() => setSnackbar((prev) => ({ ...prev, open: false }))}
          severity={snackbar.severity}
          sx={{ width: "100%" }}
        >
          {snackbar.message}
        </Alert>
      </Snackbar>
    </>
  );
};

export default ProfileDialog;
