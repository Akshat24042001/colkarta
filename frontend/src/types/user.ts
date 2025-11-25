export type CompanySummary = {
  id: number;
  name: string;
  credits_balance: number;
};

export type UserProfile = {
  id: number;
  email: string;
  full_name: string | null;
  role: string;
  company_id: number | null;
  company?: CompanySummary | null;
  phone: string | null;
  job_title: string | null;
  address_line1: string | null;
  address_line2: string | null;
  city: string | null;
  state: string | null;
  postal_code: string | null;
  country: string | null;
  profile_image_url: string | null;
  user_credits_balance: number;
  is_active: boolean;
  created_at: string;
};

export const PROFILE_EDITABLE_FIELDS = [
  "email",
  "full_name",
  "phone",
  "job_title",
  "address_line1",
  "address_line2",
  "city",
  "state",
  "postal_code",
  "country",
  "profile_image_url",
] as const;

export type EditableProfileKey = (typeof PROFILE_EDITABLE_FIELDS)[number];

export type UserProfileFormValues = Pick<UserProfile, EditableProfileKey>;

export type UserProfileUpdatePayload = Partial<Record<EditableProfileKey, string | null>>;
