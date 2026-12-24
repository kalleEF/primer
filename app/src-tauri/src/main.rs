//! Primer for Windows. This crate connects the rules in `primer-core` to a window.

// Without this line, Windows would open a console next to the window.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod commands;
mod error;
mod git;
mod practice;
mod process;
mod protocol;
mod state;
mod tutor;
mod views;

use state::AppState;
use tauri::{Manager, RunEvent};
use tauri_plugin_window_state::StateFlags;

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
            let folder = state::data_folder(app.handle())?;
            app.manage(AppState::open(folder));
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            commands::start,
            commands::show_window,
            commands::library,
            commands::update_library,
            commands::import_package,
            commands::open_package,
            commands::mark_part,
            commands::open_session,
            commands::open_hint,
            commands::answer,
            commands::answer_text,
            commands::reveal_rubric,
            commands::mark_own_text,
            commands::save_recall,
            commands::open_practice,
            commands::save_code,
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
            commands::save_settings,
            commands::open_link,
            commands::open_data_folder,
        ])
        .build(tauri::generate_context!())
        .expect("the window system has to be available")
        .run(|app, event| {
            // R would otherwise go on working after the window has closed.
            if let RunEvent::Exit = event {
                let state = app.state::<AppState>();
                state.stop(practice::PRACTICE);
                tauri::async_runtime::block_on(async {
                    practice::end(&mut *state.practice.lock().await).await;
                });
            }
        });
}
