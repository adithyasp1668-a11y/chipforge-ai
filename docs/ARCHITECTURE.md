# Runtime architecture

![ChipForge data flow](architecture.svg)

FastAPI serves the compiled React application and mediates Firebase sign-in, project storage, Agnes requests and simulation jobs. Email and password login uses Firebase Authentication REST. The browser receives an opaque session cookie. SQLite associates saved designs with the authenticated identity. Only local demo mode uses the shared local identity.

The studio sends contract name and RTL to the private worker. The worker creates a temporary directory, generates stimulus, calls Icarus and compares output against Python-generated vectors. It also runs Verilator, Yosys SAT, optimization and Graphviz. Editing RTL invalidates the current review. A failed sample or a formal counterexample blocks approval.

The catalog in verification/reference_models is the source of truth. The templates directory and JSON vectors are example snapshots of the original starter designs. Run the full local study for current results. Tool warnings and inconclusive proofs need review even if the displayed sample count passes.
