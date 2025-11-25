import PersonOutlineIcon from "@mui/icons-material/PersonOutline";
import { Button } from "@mui/material";

type ProfileButtonProps = {
  onClick: () => void;
};

const ProfileButton = ({ onClick }: ProfileButtonProps) => {
  return (
    <Button
      color="secondary"
      variant="outlined"
      startIcon={<PersonOutlineIcon />}
      onClick={onClick}
      sx={{
        borderRadius: 999,
        fontWeight: 600,
        display: { xs: "none", sm: "inline-flex" },
      }}
    >
      Profile
    </Button>
  );
};

export default ProfileButton;
