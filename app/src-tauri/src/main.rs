//! Primer for Windows. This crate connects the shared commands to a window, to R, to Claude Code and to
//! Git.

// Without this line, Windows would open a console next to the window.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod commands;
mod git;
mod practice;
mod process;
mod protocol;
mod tutor;

use practice::Practice;
use primer_commands::{AppState, Place};
use std::path::PathBuf;
use std::time::Duration;
use tauri::{AppHandle, Manager, RunEvent};
use tauri_plugin_window_state::StateFlags;

/// Longest time that other programs get to end after the window has closed.
const PATIENCE: Duration = Duration::from_secs(2);

fn main() {
    // The interface shows the window once it is ready, so the plugin must not do it earlier.
    let remembered = StateFlags::all() & !StateFlags::VISIBLE;

    tauri::Builder::default()
        .plugin(tauri_plugin_single_instance::init(|app, _, _| {
            if let Some(window) = app.get_webview_window("main") {
                let _ = window.unminimize();
                let _ = window.set_focus();
            }
        }))
        .plugin(
            tauri_plugin_window_state::Builder::default()
                .with_state_flags(remembered)
                .build(),
        )
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_opener::init())
        .register_uri_scheme_protocol(protocol::SCHEME, |context, request| {
            protocol::respond(context.app_handle(), &request)
        })
        .setup(|app| {
            let state = AppState::open(data_folder(app.handle())?, Place::Program);
            state.scan();
            app.manage(state);
            app.manage(Practice::new(()));
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            commands::start,
            commands::show_window,
            commands::take_notices,
            commands::library,
            commands::update_library,
            commands::import_package,
            commands::open_package,
            commands::completion,
            commands::cheat_sheet,
            commands::place,
            commands::open_part,
            commands::mark_part,
            commands::choose_plan,
            commands::open_session,
            commands::open_hint,
            commands::save_draft,
            commands::answer,
            commands::answer_text,
            commands::stop_marking,
            commands::reveal_rubric,
            commands::mark_own_text,
            commands::save_recall,
            commands::open_practice,
            commands::save_code,
            commands::trust_package,
            commands::practice_status,
            commands::install_packages,
            commands::run_step,
            commands::stop_step,
            commands::restart_r,
            commands::open_task_hint,
            commands::open_solution,
            commands::save_practice,
            commands::choose_data_file,
            commands::r_status,
            commands::tutor_status,
            commands::conversation,
            commands::ask_tutor,
            commands::stop_tutor,
            commands::clear_conversation,
            commands::remarks,
            commands::add_remark,
            commands::delete_remark,
            commands::remarks_message,
            commands::note_copied,
            commands::save_progress,
            commands::load_progress,
            commands::save_settings,
            commands::open_link,
            commands::open_data_folder,
        ])
        .build(tauri::generate_context!())
        .expect("the window system has to be available")
        .run(|app, event| {
            if let RunEvent::Exit = event {
                end_everything(&app.state::<AppState>(), &app.state::<Practice>());
            }
        });
}

/// Folder with the learner's data. `PRIMER_DATA` replaces it for tests.
fn data_folder(app: &AppHandle) -> tauri::Result<PathBuf> {
    match std::env::var_os("PRIMER_DATA") {
        Some(folder) if !folder.is_empty() => Ok(PathBuf::from(folder)),
        _ => app.path().app_local_data_dir(),
    }
}

/// R and the tutor would otherwise go on working after the window has closed. The program does not
/// wait long for them: Windows ends whatever is left, because it all belongs to one group.
fn end_everything(state: &AppState, practice: &Practice) {
    state.stop_everything();
    let end = async {
        practice.close(state).await;
        while !state.is_idle() {
            tokio::time::sleep(Duration::from_millis(20)).await;
        }
    };
    let _ = tauri::async_runtime::block_on(async { tokio::time::timeout(PATIENCE, end).await });
}

#[cfg(test)]
mod tests {
    use std::collections::BTreeSet;

    /// A command that is missing in one of the lists would be refused only in the finished program.
    #[test]
    fn every_command_is_declared_and_allowed() {
        let handled: BTreeSet<String> = include_str!("main.rs")
            .lines()
            .filter_map(|line| line.trim().strip_prefix("commands::")?.strip_suffix(','))
            .map(str::to_owned)
            .collect();
        let declared: BTreeSet<String> = include_str!("../build.rs")
            .lines()
            .filter_map(|line| line.trim().strip_prefix('"')?.strip_suffix("\","))
            .map(str::to_owned)
            .collect();
        let allowed: BTreeSet<String> = include_str!("../capabilities/main.json")
            .lines()
            .filter_map(|line| {
                let name = line.trim().trim_end_matches(',').trim_matches('"');
                name.strip_prefix("allow-")
            })
            .map(|name| name.replace('-', "_"))
            .collect();
        assert!(handled.len() > 30);
        assert_eq!(handled, declared);
        assert_eq!(handled, allowed);
    }
}
