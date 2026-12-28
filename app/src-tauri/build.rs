//! Prepares resources, permissions and the Windows program information.

/// Commands of the program. Declared commands are refused unless `capabilities/main.json` allows
/// them, so nothing else in the window can call them.
const COMMANDS: &[&str] = &[
    "start",
    "show_window",
    "take_notices",
    "library",
    "update_library",
    "import_package",
    "open_package",
    "completion",
    "cheat_sheet",
    "place",
    "open_part",
    "mark_part",
    "choose_plan",
    "open_session",
    "open_hint",
    "save_draft",
    "answer",
    "answer_text",
    "stop_marking",
    "reveal_rubric",
    "mark_own_text",
    "save_recall",
    "open_practice",
    "save_code",
    "trust_package",
    "practice_status",
    "install_packages",
    "run_step",
    "stop_step",
    "restart_r",
    "open_task_hint",
    "open_solution",
    "save_practice",
    "choose_data_file",
    "r_status",
    "tutor_status",
    "conversation",
    "ask_tutor",
    "stop_tutor",
    "clear_conversation",
    "remarks",
    "add_remark",
    "delete_remark",
    "remarks_message",
    "note_copied",
    "save_progress",
    "load_progress",
    "save_settings",
    "open_link",
    "open_data_folder",
];

fn main() {
    let manifest = tauri_build::AppManifest::new().commands(COMMANDS);
    let attributes = tauri_build::Attributes::new().app_manifest(manifest);
    if let Err(error) = tauri_build::try_build(attributes) {
        // Cargo shows what a build script prints before it fails.
        println!("{error:#}");
        std::process::exit(1);
    }
}
