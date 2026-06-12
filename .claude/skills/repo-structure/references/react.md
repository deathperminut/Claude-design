# React frontend layout

## Structure
```
src/
├─ assets/         # images, icons, static resources
├─ components/     # reusable, SELF-CONTAINED components
│  ├─ Button/
│  │  ├─ Button.jsx
│  │  ├─ Button.module.css
│  │  └─ Button.test.jsx
│  └─ Header/ ...
├─ context/        # Context API and providers
├─ hooks/          # custom hooks
├─ pages/          # page-level views, each in its own folder
│  ├─ Home/        (Home.jsx + Home.module.css)
│  └─ Dashboard/   (Dashboard.jsx + Dashboard.module.css)
├─ services/       # API layer
│  ├─ axiosInstance.js   # axios client: baseURL, interceptors, headers
│  ├─ endpoints.js       # all backend routes in one place
│  ├─ authService.js     # login / refresh / logout
│  └─ userService.js     # per-domain calls
├─ utils/          # utility functions
├─ styles/         # global.css, variables.css (shared only)
├─ App.jsx
├─ App.css
└─ index.js        # entry point
.gitignore
.env               # LOCAL testing only, NEVER committed
.env.example       # documents every variable
```

## Rules
1. Components are SELF-CONTAINED: JSX + its own CSS Module + its own test live
   together in the component folder. Never edit `global.css` from inside a
   component.
2. Styles: CSS Modules scope styles to the component; `styles/` only holds shared
   variables and globals.
3. Routing: React Router; a page's sub-routes live inside that page's folder.
4. API: centralize the axios client (`axiosInstance.js`) with baseURL + token
   interceptor; centralize routes in `endpoints.js`; one service file per domain.
   Components call services, never axios directly.

## Component pattern
```jsx
// components/Button/Button.jsx
import styles from './Button.module.css';

export default function Button({ text, onClick }) {
  return <button className={styles.button} onClick={onClick}>{text}</button>;
}
```
Each component ships a unit test (@testing-library/react) asserting expected
behavior.

## Documentation (mandatory)
JSDoc on every exported function/hook/service: `@param`, `@returns`, description.
Document props at the top of the component. Intention-revealing names.