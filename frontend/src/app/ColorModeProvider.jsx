import { useMemo, useState } from "react";
import { CssBaseline, ThemeProvider } from "@mui/material";
import { ColorModeContext } from "./colorMode.js";
import createAppTheme from "./theme.js";

function getSavedMode() {
  try {
    const savedMode = window.localStorage.getItem("aerosecure-theme");
    return savedMode === "light" ? "light" : "dark";
  } catch {
    return "dark";
  }
}

export default function ColorModeProvider({ children }) {
  const [mode, setMode] = useState(getSavedMode);

  function toggleColorMode() {
    setMode((currentMode) => {
      const nextMode = currentMode === "light" ? "dark" : "light";

      try {
        window.localStorage.setItem("aerosecure-theme", nextMode);
      } catch {
        // The theme still switches if browser storage is unavailable.
      }

      return nextMode;
    });
  }

  const theme = useMemo(() => createAppTheme(mode), [mode]);
  const contextValue = useMemo(
    () => ({ mode, toggleColorMode }),
    [mode],
  );

  return (
    <ColorModeContext.Provider value={contextValue}>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        {children}
      </ThemeProvider>
    </ColorModeContext.Provider>
  );
}
