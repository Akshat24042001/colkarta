import apiClient from "./apiClient";
import type { UserProfile, UserProfileUpdatePayload } from "../types/user";

export const fetchCurrentUserProfile = async (): Promise<UserProfile> => {
  const { data } = await apiClient.get<UserProfile>("/users/me");
  return data;
};

export const updateCurrentUserProfile = async (
  payload: UserProfileUpdatePayload,
): Promise<UserProfile> => {
  const { data } = await apiClient.put<UserProfile>("/users/me", payload);
  return data;
};
