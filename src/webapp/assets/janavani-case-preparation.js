(() => {
  const form = document.getElementById("case-preparation-form");
  const vault = window.JanavaniLocalVault;
  if (!form || !vault) return;
  const field = id => document.getElementById(id);
  const status = field("preparation-local-status");
  const setStatus = text => { status.textContent = text; };
  const localId = form.elements.namedItem("local_draft_id").value;
  const serverCaseId = field("preparation-case-id").value;
  const caseType = field("preparation-case-type").value;
  const templateIds = {
    complaint: "complaint.general", corruption: "complaint.general",
    misbehaviour: "complaint.general", transfer_concern: "complaint.general",
    grievance: "grievance.service", rti: "rti.records",
    petition: "petition.general", appeal: "petition.general",
    representation: "representation.general", objection: "representation.general",
    non_consent: "representation.general", other: "contract.general"
  };
  let scope = null;
  let draft = null;
  let ready = false;
  const controls = () => [...form.querySelectorAll("input:not([type=hidden]), textarea, button")];
  const failClosed = message => {
    controls().forEach(control => { control.disabled = true; });
    setStatus(message);
  };
  const saveLocal = async () => {
    if (!scope || !draft) throw new Error("The local draft is not ready.");
    await vault.saveDraft(scope, {
      case_id: draft.case_id, server_case_id: draft.server_case_id,
      case_type: caseType, subject: field("preparation-subject").value,
      narrative: field("preparation-issue").value
    });
    draft.subject = field("preparation-subject").value;
    draft.narrative = field("preparation-issue").value;
    setStatus("Changes saved in this browser. They are still your local copy.");
  };
  (async () => {
    try {
      scope = await vault.resolveScope();
      draft = await vault.getDraft(scope, localId);
      if (!draft || draft.server_case_id !== serverCaseId || draft.case_type !== caseType) {
        throw new Error("This browser draft is not linked to the selected Case. Return to the workspace and reopen the correct draft.");
      }
      field("preparation-subject").value = draft.subject || "";
      field("preparation-issue").value = draft.narrative || "";
      field("preparation-template-id").value = templateIds[caseType] || "";
      if (caseType === "rti") {
        field("requested-documents").required = true;
        field("preparation-jurisdiction").required = true;
      }
      if (caseType === "other") {
        field("requested-conditions").required = true;
        field("preparation-jurisdiction").required = true;
      }
      ready = true;
      setStatus("Local draft loaded. You can edit it before consenting to server processing.");
    } catch (error) {
      failClosed(error.message || "Could not load the local browser draft.");
    }
  })();
  field("save-preparation-local").addEventListener("click", async () => {
    try {
      if (!ready) throw new Error("The local draft has not loaded.");
      await saveLocal();
    } catch (error) {
      setStatus(error.message);
    }
  });
  form.addEventListener("submit", event => {
    if (!ready) {
      event.preventDefault();
      setStatus("Wait for the local draft to load before preparing the document.");
      return;
    }
    if (!form.reportValidity()) {
      event.preventDefault();
      return;
    }
    event.preventDefault();
    const action = form.elements.namedItem("action_id");
    action.value = "web-preparation-" + (crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36));
    saveLocal().then(() => form.submit()).catch(error => setStatus(error.message));
  });
})();
