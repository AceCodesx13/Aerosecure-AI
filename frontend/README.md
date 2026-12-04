## Frontend dependencies

The frontend uses:

- **React and React DOM** to build and render the interface.
- **Vite and `@vitejs/plugin-react`** to run and build the React app.
- **MUI Material and MUI Icons** for interface components and icons.
- **MUI X Data Grid** for the orders table.
- **Emotion** as MUI’s styling engine.
- **React Router** for navigation between pages.
- **Concurrently** to start the frontend and backend together.
- **ESLint** to check frontend code for common issues.

Install the frontend dependencies from the repository root:

```bash
npm --prefix frontend install
```

## Run the dashboard

Make sure the project’s `.venv` exists at the repository root and the backend’s Python dependencies are installed in it. Node.js and npm must also be installed.

From the repository root, start the backend and frontend with:

```bash
AEROSECURE_AUTH_SECRET="local-development-secret-at-least-32-characters" npm --prefix frontend run dev
```

Open the Vite address shown in the terminal, usually `http://localhost:5173`. Press `Ctrl+C` to stop both servers.

Sign in with one of the prototype accounts:

| Username | Password | Access level |
|---|---|---|
| `student` | `student-test` | Unrestricted orders |
| `mentor` | `mentor-test` | Unrestricted and Restricted orders |
| `administrator` | `admin-test` | All orders |

The role comes from the authenticated account. It cannot be selected or overridden in the dashboard.
