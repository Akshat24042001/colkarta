import PersonOutlineIcon from "@mui/icons-material/PersonOutline";
import {
  AppBar,
  Box,
  Container,
  IconButton,
  Paper,
  Stack,
  Tab,
  Tabs,
  Typography,
} from "@mui/material";
import type { SyntheticEvent } from "react";
import { useState } from "react";
import ProfileButton from "./components/ProfileButton";
import ProfileDialog from "./components/ProfileDialog";
import "./App.css";

const App = () => {
  const [navValue, setNavValue] = useState(0);
  const [profileOpen, setProfileOpen] = useState(false);

  const handleTabChange = (_event: SyntheticEvent, newValue: number) => {
    setNavValue(newValue);
    if (newValue === 1) {
      setProfileOpen(true);
    }
  };

  const handleProfileClose = () => {
    setProfileOpen(false);
    setNavValue(0);
  };

  return (
    <Box className="app-shell">
      <AppBar
        position="sticky"
        color="transparent"
        elevation={0}
        sx={{
          backgroundColor: "rgba(255,255,255,0.9)",
          backdropFilter: "blur(14px)",
          borderBottom: "1px solid rgba(148,163,184,0.3)",
        }}
      >
        <Stack direction="row" alignItems="center" spacing={2} sx={{ px: 2 }}>
          <Typography variant="h6" fontWeight={700} sx={{ py: 1.5, flexGrow: 1 }}>
            ColKarta Console
          </Typography>
          <Tabs
            value={navValue}
            onChange={handleTabChange}
            textColor="secondary"
            indicatorColor="secondary"
            sx={{ display: { xs: "none", md: "flex" } }}
          >
            <Tab label="Dashboard" />
            <Tab label="Profile" />
          </Tabs>
          <ProfileButton onClick={() => setProfileOpen(true)} />
          <IconButton
            color="secondary"
            sx={{ display: { xs: "inline-flex", sm: "none" } }}
            onClick={() => setProfileOpen(true)}
          >
            <PersonOutlineIcon />
          </IconButton>
        </Stack>
      </AppBar>

      <Container maxWidth="lg" sx={{ py: { xs: 3, md: 6 } }}>
        <div className="dashboard-hero">
          <h1>Welcome back 👋</h1>
          <p>
            Monitor credits, manage creative templates, and keep your profile in sync so
            the rest of your team always knows how to reach you.
          </p>
        </div>
        <Stack spacing={3}>
          <Paper elevation={0} sx={{ p: { xs: 3, md: 4 }, borderRadius: 3 }}>
            <Typography variant="h6" fontWeight={600}>
              Profile quick access
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1.5 }}>
              Click the Profile tab in the navigation bar (or the button above) to open
              your account details, update contact information, and review company
              access in one place.
            </Typography>
          </Paper>
        </Stack>
      </Container>

      <ProfileDialog open={profileOpen} onClose={handleProfileClose} />
    </Box>
  );
};

export default App;
