use janavani_core::CaseStatus;
use serde_json::Value;
use std::collections::BTreeMap;
use std::fs;
use std::path::PathBuf;

fn fixture_path() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("../../tests/fixtures/civic_case_transitions.json")
}

#[test]
fn rust_lifecycle_matches_canonical_transition_fixture() {
    let source = fs::read_to_string(fixture_path()).expect("transition fixture must exist");
    let mut expected: BTreeMap<String, Vec<String>> =
        serde_json::from_str(&source).expect("transition fixture must be valid JSON");
    for targets in expected.values_mut() {
        targets.sort();
    }

    let statuses = [
        CaseStatus::Draft,
        CaseStatus::Review,
        CaseStatus::Ready,
        CaseStatus::Submitting,
        CaseStatus::Queued,
        CaseStatus::Submitted,
        CaseStatus::Acknowledged,
        CaseStatus::FollowUp,
        CaseStatus::InProgress,
        CaseStatus::Responded,
        CaseStatus::Resolved,
        CaseStatus::Escalated,
        CaseStatus::Closed,
        CaseStatus::Archived,
    ];

    let mut actual = BTreeMap::new();
    for status in statuses {
        let key = serde_json::to_value(status).unwrap().as_str().unwrap().to_owned();
        let mut targets = Vec::new();
        for target in statuses {
            if status.can_transition(target) {
                targets.push(serde_json::to_value(target).unwrap().as_str().unwrap().to_owned());
            }
        }
        targets.sort();
        actual.insert(key, targets);
    }

    assert_eq!(actual, expected);
}

#[test]
fn ready_case_can_return_to_review_and_reapprove_new_document_revision() {
    let mut case = CivicCase::new(
        "case-review-again",
        CaseType::Complaint,
        "Delayed public service",
        "The requested service has not been delivered.",
    );
    case.consent_refs.push("consent-1".into());
    case.start_review("event-1", "2026-08-24T00:00:00Z", None).unwrap();
    case.mark_ready(
        "event-2",
        "2026-08-24T00:01:00Z",
        None,
        "document-approval:v1:synthetic-initial",
    ).unwrap();

    case.start_review("event-3", "2026-08-24T00:02:00Z", None).unwrap();
    assert_eq!(case.status, CaseStatus::Review);
    let approval = case.mark_ready(
        "event-4",
        "2026-08-24T00:03:00Z",
        None,
        "document-approval:v1:synthetic-revision-2",
    ).unwrap();

    assert_eq!(case.status, CaseStatus::Ready);
    assert_eq!(
        approval.source_ref.as_deref(),
        Some("document-approval:v1:synthetic-revision-2"),
    );
}
