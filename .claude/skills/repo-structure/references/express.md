# Express API layout (Node backend)

## Structure
```
src/
├─ controllers/   # handle requests/responses             user.controller.js
├─ routes/        # define endpoints, connect controllers  user.routes.js
├─ services/      # business logic + DB/API access         user.service.js
├─ models/        # data models (Mongoose/Sequelize)       User.js
├─ middlewares/   # auth, validation, logging, errors      auth.js
├─ utils/         # helper functions                       hashPassword.js
├─ config/        # env + DB configuration                 db.js
├─ app.js         # Express config + global middleware
└─ server.js      # initialize / start the server
tests/            # unit + integration   services/user.service.test.js
.env              # local config, NEVER committed
.env.example      # documents every variable
```

## Layering rule (strict)
routes → controllers → services → models. Controllers handle HTTP only; services
hold business logic and data access; models hold persistence. `app.js` wires
Express and global middleware; `server.js` only boots the listener.

## Documentation (mandatory)
Every function gets a JSDoc block: `@param` (type + meaning) for each input,
`@returns` for the output, and a one-line description. Intention-revealing names;
choose the right structure (Map for lookup, Set for membership, etc.).