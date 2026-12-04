import { useState } from "react";
import {
  Alert,
  Box,
  Button,
  Paper,
  Stack,
  TextField,
  Typography,
} from "@mui/material";

import { login } from "./auth.js";


export default function LoginPage({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setSubmitting(true);
    setError("");

    try {
      onLogin(await login(username, password));
    } catch (requestError) {
      setError(requestError.message || "Could not sign in.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <Box
      sx={{
        minHeight: "100vh",
        display: "grid",
        placeItems: "center",
        px: 2,
        background: (theme) =>
          `radial-gradient(circle at top left, rgba(22,140,140,0.25), transparent 42%), ${theme.palette.background.default}`,
      }}
    >
      <Paper variant="outlined" sx={{ width: "100%", maxWidth: 440, p: 4 }}>
        <Stack component="form" spacing={2.5} onSubmit={handleSubmit}>
          <Box>
            <Typography variant="overline" color="secondary.main">
              AEROSECURE AI
            </Typography>
            <Typography variant="h4" component="h1" fontWeight={700}>
              Sign in
            </Typography>
            <Typography color="text.secondary" sx={{ mt: 1 }}>
              Your account determines which order classifications you can view.
            </Typography>
          </Box>

          {error && <Alert severity="error">{error}</Alert>}

          <TextField
            label="Username"
            value={username}
            onChange={(event) => setUsername(event.target.value)}
            autoComplete="username"
            required
            autoFocus
          />
          <TextField
            label="Password"
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            autoComplete="current-password"
            required
          />
          <Button type="submit" variant="contained" size="large" disabled={submitting}>
            {submitting ? "Signing in…" : "Sign in"}
          </Button>
        </Stack>
      </Paper>
    </Box>
  );
}
