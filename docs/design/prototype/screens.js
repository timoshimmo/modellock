// Illustrative copy and navigation only. No actions persist or execute.
const screens = {
  "BRD-001": {
    title: "Brand guidelines", kicker: "MODELLOCK by Echiche", heading: "Show what the model supports",
    body: "Help designers explore a finish while keeping the source in view. Describe each check in plain language.",
    rows: [["Identity", "MODELLOCK by Echiche"], ["Voice", "Calm, precise, direct"], ["Example", "Camera check pending"], ["Logo use", "Concept review only"]],
    primary: "Explore onboarding", next: "ONB-001", secondary: "View sign-in", back: "AUTH-001",
    states: {
      empty: "No identity direction selected.", loading: "Loading concept notes.",
      error: "The concept sheet is unavailable. Reopen the brief.", warning: "These visual directions are provisional.",
      blocked: "Production use needs signed brand approval.", approval: "The founder needs to review the alternatives.",
      progress: "Preparing the concept comparison.", success: "The brand brief is ready to review.",
      offline: "Reconnect to check the latest concept notes.", recovery: "Reopen the brief and compare the proposed directions."
    }
  },
  "AUTH-001": {
    title: "Account access", kicker: "Private workspace", heading: "Sign in to your projects",
    body: "Explore the account flow with a sample profile. Leave real credentials out of this preview.",
    rows: [["Sign in", "Email and password"], ["New account", "Registration preview"], ["Forgot password", "Recovery by email"]],
    primary: "Preview projects", next: "PROJ-001", secondary: "Explore onboarding", back: "ONB-001",
    states: {
      empty: "Enter your account email to begin.", loading: "Checking the session.",
      error: "Sign-in failed. Check your details or request recovery.", warning: "Your session is about to expire.",
      blocked: "Your session expired. Sign in again.", approval: "Confirm the sign-in request on your device.",
      progress: "Waiting for the identity service.", success: "The project dashboard preview is ready.",
      offline: "Reconnect before trying to sign in.", recovery: "Request a new recovery link and check your inbox."
    }
  },
  "ONB-001": {
    title: "Getting started", kicker: "First project", heading: "Start with your design model",
    body: "Create a project, check its export route and inspect the import before proposing visual changes.",
    rows: [["Project", "Courtyard House"], ["Model source", "IFC or FBX export"], ["Route coverage", "Varies by version"], ["Starting mode", "Strict Render"]],
    primary: "Preview first project", next: "PROJ-001", secondary: "Check compatibility", back: "REG-001",
    states: {
      empty: "Choose a name for your first project.", loading: "Looking up export guidance.",
      error: "Project creation could not be confirmed. Check the dashboard.", warning: "A file extension alone cannot establish compatibility.",
      blocked: "Sign in before creating a private project.", approval: "Review the project name and owner before creation.",
      progress: "Preparing the project workspace.", success: "The sample project is ready to explore.",
      offline: "The project name is still a draft.", recovery: "Reconnect and check for an existing project before retrying."
    }
  },
  "PROJ-001": {
    title: "Projects", kicker: "My workspace", heading: "Courtyard House",
    body: "Resume the kitchen study or review the source file. Archive a project to remove it from the active list.",
    rows: [["Owner", "You · private"], ["Revision", "07 · Kitchen study"], ["Last activity", "Finish proposal"], ["Status", "Checks pending"]],
    primary: "Open workspace", next: "SCN-001", secondary: "Preview new project", back: "ONB-001",
    states: {
      empty: "Create your first project to organise models and revisions.", loading: "Loading projects you own.",
      error: "Projects could not load. Retry the list.", warning: "A newer project revision may be available.",
      blocked: "Project access requires a current owner session.", approval: "Review the project name before archiving.",
      progress: "Refreshing recent activity.", success: "The sample project is visible in the active list.",
      offline: "Project activity may be outdated. Changes are unavailable.", recovery: "Refresh the list and reopen the latest revision."
    }
  },
  "FILE-001": {
    title: "Upload model", kicker: "Courtyard House", heading: "Check the export details",
    body: "Review the model and linked textures together. The exact exporter build and upload limits still need confirmation.",
    rows: [["Source", "Courtyard.ifc"], ["Export route", "Revit · IFC4"], ["Build", "Unknown"], ["Companions", "Texture folder pending"]],
    primary: "Preview import audit", next: "FILE-002", secondary: "Check export route", back: "REG-001",
    states: {
      empty: "Choose a model and its companion assets.", loading: "Reading the file manifest.",
      error: "The file signature does not match. Check the export.", warning: "Confirm the exporter build and linked texture paths.",
      blocked: "Upload limits are unavailable. Wait for the current policy.", approval: "Review the files and their source before transfer.",
      progress: "Waiting for the next part acknowledgement.", success: "The sample file list is ready for review.",
      offline: "Transfer paused. Keep the original files available.", recovery: "Recheck the session and resume from the last acknowledged part."
    }
  },
  "FILE-002": {
    title: "Import audit", kicker: "Courtyard.ifc", heading: "Import evidence pending",
    body: "Review recovered objects and missing assets separately. Confirm units and object identity before relying on the model.",
    rows: [["Route", "Revit · IFC4"], ["Recovered objects", "Awaiting inventory"], ["Missing assets", "Texture list pending"], ["Render eligibility", "Blocked"]],
    primary: "Inspect sample scene", next: "SCN-001", secondary: "Review source", back: "FILE-001",
    states: {
      empty: "Choose a source file to start an audit.", loading: "Loading import diagnostics.",
      error: "The import stopped. Review the adapter diagnostic.", warning: "Missing textures may change appearance.",
      blocked: "Unknown units prevent verified rendering.", approval: "Review the source before requesting another import.",
      progress: "Checking object identity and units.", success: "The example audit summary is available. Checks remain pending.",
      offline: "Live import status is unavailable.", recovery: "Review the export settings and retry only after correcting the issue."
    }
  },
  "REG-001": {
    title: "Compatibility", kicker: "Export directory", heading: "Check an exact route",
    body: "Match the application, version, exporter and format. A result for one build cannot establish support for another.",
    rows: [["Application", "Revit"], ["Version", "Select exact build"], ["Format", "IFC4"], ["Published evidence", "Unavailable in preview"]],
    primary: "View file details", next: "FILE-001", secondary: "Getting started", back: "ONB-001",
    states: {
      empty: "No published profile matches these filters.", loading: "Searching published profiles.",
      error: "The directory is unavailable. Retry the search.", warning: "Check the last test date and each capability limitation.",
      blocked: "A withdrawn result cannot support a compatibility claim.", approval: "This route awaits review before publication.",
      progress: "Matching exporter and importer versions.", success: "Sample filters are ready. No route has been validated here.",
      offline: "Reconnect to confirm publication status.", recovery: "Check the exact build and remove unrelated filters."
    }
  },
  "REG-002": {
    title: "Registry review", kicker: "Internal · publisher", heading: "Review route evidence",
    body: "A tester supplies an immutable run. An independent reviewer checks limitations before the publisher can release it.",
    rows: [["Test route", "Revit · IFC4"], ["Run evidence", "Awaiting fixture hash"], ["Profile", "Review pending"], ["Publication", "Draft"]],
    primary: "Preview directory", next: "REG-001", secondary: "Operations", back: "OPS-001",
    states: {
      empty: "No test runs are awaiting review.", loading: "Loading permitted test metadata.",
      error: "Evidence could not be retrieved. Recheck the run reference.", warning: "An importer change can make a published result stale.",
      blocked: "Publication requires an independent authorised reviewer.", approval: "Check the profile, redactions and limitations before publication.",
      progress: "Comparing the recorded builds with the proposed profile.", success: "The sample review checklist is ready. Publication remains pending.",
      offline: "Publishing and withdrawal require a live session.", recovery: "Withdraw stale claims through review and request a new test run."
    }
  },
  "SCN-001": {
    title: "3D workspace", kicker: "Courtyard House · Revision 07", heading: "Kitchen study",
    body: "Explore the kitchen from Camera 02. Use the object tree to inspect a selection without moving the locked camera.",
    rows: [["Scene", "Kitchen · Source"], ["Camera 02", "Locked"], ["Object tree", "Kitchen › Island"], ["Mode", "Strict Render"]],
    primary: "Inspect island", next: "SCN-002", secondary: "View import audit", back: "FILE-002",
    states: {
      empty: "Choose a scene to inspect its object tree.", loading: "Loading the kitchen viewport.",
      error: "The viewport is unavailable. Use the object tree.", warning: "The display model may omit unsupported details.",
      blocked: "The locked camera cannot be moved by a finish proposal.", approval: "Review any new camera as a separate change.",
      progress: "Preparing the scene hierarchy.", success: "The sample scene is ready to inspect.",
      offline: "Only the last displayed scene is available.", recovery: "Reload revision 07 and restore Camera 02 before proceeding."
    }
  },
  "SCN-002": {
    title: "Object inspector", kicker: "Kitchen · Revision 07", heading: "Kitchen island",
    body: "Inspect the source finish and protected placement. Confirm the source mapping before proposing a change.",
    rows: [["Object", "Island · 01"], ["Source finish", "Ash"], ["Transform", "Source placement locked"], ["Identity check", "Pending"]],
    primary: "Discuss finish", next: "CHAT-001", secondary: "View workspace", back: "SCN-001",
    states: {
      empty: "Choose an object in the viewport or tree.", loading: "Looking up source properties.",
      error: "Object details are unavailable. Select the object again.", warning: "The source mapping has not been confirmed.",
      blocked: "An ambiguous object cannot receive a targeted change.", approval: "Confirm the selected island before reviewing its finish.",
      progress: "Matching the selection to the source object.", success: "The sample inspector shows the selected island.",
      offline: "Current object facts cannot be checked offline.", recovery: "Reload the tree and compare source identifiers."
    }
  },
  "CHAT-001": {
    title: "Conversation", kicker: "Kitchen island · Camera 02", heading: "Explore a darker finish",
    body: "“Can we try smoked oak on the kitchen island?” Review the proposed target and finish before any change.",
    rows: [["Context", "Revision 07 · Strict Render"], ["Selection", "Kitchen island only"], ["Attachments", "None"], ["Clarification", "Keep surrounding ash?"]],
    primary: "Review proposal", next: "CHAT-002", secondary: "Inspect selection", back: "SCN-002",
    states: {
      empty: "Describe the finish you want to explore.", loading: "Loading the conversation for this revision.",
      error: "The response stopped. Check the last complete message.", warning: "Confirm whether the neighbouring cabinets should stay ash.",
      blocked: "A request to reshape the island conflicts with Strict Render.", approval: "Review the proposal separately before any change.",
      progress: "Drafting a response for the selected island.", success: "The sample proposal is ready for review.",
      offline: "The draft has not been sent.", recovery: "Reconnect and confirm the object and revision before resending."
    }
  },
  "CHAT-002": {
    title: "Review proposal", kicker: "Revision 07 · Strict Render", heading: "Ash to smoked oak",
    body: "Change only the island finish. Keep the geometry and Camera 02 locked. Approval is unavailable while checks are pending.",
    rows: [["Target", "Kitchen island"], ["Finish", "Ash → Smoked oak"], ["Confidence", "Not assessed"], ["Permission", "Policy check pending"]],
    primary: "Inspect proposed finish", next: "MAT-001", secondary: "Revisit request", back: "CHAT-001",
    states: {
      empty: "No change has been proposed.", loading: "Loading the proposed values and target.",
      error: "Policy checks failed to load. Leave the proposal unchanged.", warning: "A new revision makes this proposal stale.",
      blocked: "Pending policy checks prevent approval.", approval: "Review scope before choosing approval or rejection. Neither action runs here.",
      progress: "Comparing the proposal with revision 07.", success: "The proposal details are visible. No change was applied.",
      offline: "Approval requires a live revision check.", recovery: "Refresh the selection and request a new plan for the current revision."
    }
  },
  "MAT-001": {
    title: "Materials and lighting", kicker: "Kitchen island · Proposal", heading: "Smoked oak",
    body: "Compare the proposed finish with the source ash. The proposal excludes displacement, lighting and environment changes.",
    rows: [["Material variant", "Smoked oak · Draft"], ["PBR maps", "Texture review pending"], ["UV and scale", "Check required"], ["Lighting", "Keep source settings"]],
    primary: "Preview render setup", next: "RND-001", secondary: "Review proposal", back: "CHAT-002",
    states: {
      empty: "Select a material assignment to compare finishes.", loading: "Loading material properties.",
      error: "The texture is unavailable. Check the companion assets.", warning: "Unconfirmed UV scale may distort the grain.",
      blocked: "Displacement is outside the proposed finish change.", approval: "Review the island assignment before any override.",
      progress: "Inspecting map references and colour spaces.", success: "The sample swatch is available. The source finish is unchanged.",
      offline: "Material references cannot be refreshed.", recovery: "Restore missing maps and compare the grain scale again."
    }
  },
  "RND-001": {
    title: "Render setup", kicker: "Revision 07 · Strict Render", heading: "Camera 02",
    body: "Review the still image settings. The proposed finish is unapproved and no cloud job has been submitted.",
    rows: [["Profile", "Final still · Draft"], ["Estimate", "Unavailable"], ["Allowance", "Check required"], ["Queue", "Not submitted"]],
    primary: "Preview report", next: "VER-001", secondary: "Review allowance", back: "BILL-001",
    states: {
      empty: "Choose a camera and output profile.", loading: "Requesting an estimate for this view.",
      error: "No estimate returned. Check job history before retrying.", warning: "An earlier estimate may have expired.",
      blocked: "Submission requires eligibility, approval and allowance checks.", approval: "Review the estimate and allowance before confirming a job.",
      progress: "Waiting for queue status. Cancellation needs acknowledgement.", success: "The setup summary is ready. No job has started.",
      offline: "Live progress and cancellation are unavailable.", recovery: "Reconnect and check the existing attempt before requesting a retry."
    }
  },
  "VER-001": {
    title: "Verification report", kicker: "Revision 07 · Camera 02", heading: "Checks pending",
    body: "Each result needs evidence tied to the same baseline, revision and camera. No verification evidence is attached.",
    rows: [["Import fidelity", "Pending"], ["Geometry", "Pending"], ["Camera", "Pending"], ["Appearance", "Pending"]],
    primary: "View history", next: "HIST-001", secondary: "Review render setup", back: "RND-001",
    states: {
      empty: "Select a render attempt to inspect its evidence.", loading: "Looking up comparison records.",
      error: "The evidence could not be loaded. No outcome can be confirmed.", warning: "A finished image alone cannot confirm geometry fidelity.",
      blocked: "Missing evidence prevents a verified result.", approval: "Review each limitation before sharing a report.",
      progress: "Awaiting independent comparison results.", success: "The sample report is visible. All checks remain pending.",
      offline: "Evidence freshness cannot be checked offline.", recovery: "Reload the attempt and match its baseline and camera references."
    }
  },
  "HIST-001": {
    title: "History and gallery", kicker: "Courtyard House", heading: "Revision 07",
    body: "Compare with the previous revision. Restoring would create a new version and preserve both originals.",
    rows: [["Parent", "Revision 06"], ["View", "Camera 02"], ["Smoked oak", "Proposal only"], ["Download", "No output available"]],
    primary: "Open workspace", next: "SCN-001", secondary: "View report", back: "VER-001",
    states: {
      empty: "No rendered images are available for this view.", loading: "Loading revision history.",
      error: "Lineage could not be confirmed. Reopen the project.", warning: "Check the active revision before comparing images.",
      blocked: "Download needs an available output and current access.", approval: "Review the parent revision before restoring as new.",
      progress: "Matching the selected versions and cameras.", success: "The example lineage is visible. No restore occurred.",
      offline: "Restoring and downloading require a connection.", recovery: "Refresh history and request a new download grant if eligible."
    }
  },
  "BILL-001": {
    title: "Usage and allowance", kicker: "Pilot workspace", heading: "Review available usage",
    body: "Check the allowance and any outstanding reservations before rendering. This preview records no usage.",
    rows: [["Pilot allowance", "Pending"], ["Current estimate", "Unavailable"], ["Reservations", "No sample entries"], ["Ledger", "No sample activity"]],
    primary: "Return to render setup", next: "RND-001", secondary: "View projects", back: "PROJ-001",
    states: {
      empty: "There are no ledger entries to display.", loading: "Checking the latest allowance.",
      error: "Usage could not be retrieved. Retry the balance check.", warning: "A pending reservation can reduce available usage.",
      blocked: "A new job needs a confirmed allowance.", approval: "Review the proposed usage before reserving it.",
      progress: "Reconciling job attempts with ledger entries.", success: "The sample ledger view is ready. No usage was reserved.",
      offline: "The latest balance is unavailable offline.", recovery: "Refresh the ledger and check pending reservations before retrying."
    }
  },
  "PRIV-001": {
    title: "Privacy and settings", kicker: "Account preferences", heading: "Control project access",
    body: "Review consent and data requests separately. Support access to project content requires a reason, approval and an expiry.",
    rows: [["Theme", "Study selection"], ["AI training consent", "Not granted"], ["Data requests", "Export or deletion"], ["Support access", "No active grant"]],
    primary: "View projects", next: "PROJ-001", secondary: "Account access", back: "AUTH-001",
    states: {
      empty: "No data requests are awaiting review.", loading: "Loading account preferences.",
      error: "The preference change was not confirmed. Check the current setting.", warning: "A retention hold can delay deletion.",
      blocked: "A held record cannot be confirmed as deleted.", approval: "Review affected files and derived records before requesting deletion.",
      progress: "Checking dependencies and backup retention.", success: "The settings preview is ready. No consent changed.",
      offline: "Consent updates require a live connection.", recovery: "Reconnect and check the request status before submitting again."
    }
  },
  "OPS-001": {
    title: "Operations", kicker: "Internal · Role restricted", heading: "Review service health",
    body: "Use permitted diagnostics to investigate an issue. A support role alone grants no access to project content.",
    rows: [["Job monitor", "No sample jobs"], ["Registry", "Draft review"], ["Incidents", "Status unavailable"], ["Support", "Metadata only"]],
    primary: "View registry review", next: "REG-002", secondary: "Privacy settings", back: "PRIV-001",
    states: {
      empty: "No incidents match the selected scope.", loading: "Loading permitted service metrics.",
      error: "Diagnostics are unavailable. Check the incident reference.", warning: "Delayed metrics can hide a recent failure.",
      blocked: "Customer content requires a separate time-limited grant.", approval: "An authorised reviewer must confirm the support reason and scope.",
      progress: "Refreshing queue and incident summaries.", success: "The sample operations overview is ready. Access is unchanged.",
      offline: "Current incident status is unavailable offline.", recovery: "Reauthenticate and refresh the permitted diagnostics."
    }
  }
};
