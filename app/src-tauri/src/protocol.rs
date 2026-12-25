//! Delivery of the toy example and of figures to the window.
//!
//! The files come from packages and count as untrusted. Each answer therefore carries rules that
//! forbid any access to the network, and the toy example runs in its own closed area.

use crate::state::AppState;
use percent_encoding::percent_decode_str;
use primer_core::Package;
use std::borrow::Cow;
use tauri::http::{Request, Response, StatusCode, header};
use tauri::{AppHandle, Manager};

/// Scheme of the addresses.
pub const SCHEME: &str = "package";

const PAGE_RULES: &str = "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; \
                          img-src data:; font-src data:; webrtc 'block'; form-action 'none'; \
                          base-uri 'none'; sandbox allow-scripts";
const FIGURE_RULES: &str = "default-src 'none'; style-src 'unsafe-inline'; img-src data:; sandbox";

/// Address of a file in a package. Windows does not support own schemes in its web view, so Tauri
/// uses a host name there.
pub fn address(package: &str, path: &str) -> String {
    if cfg!(windows) {
        format!("http://{SCHEME}.localhost/{package}/{path}")
    } else {
        format!("{SCHEME}://localhost/{package}/{path}")
    }
}

/// Answers a request for a file.
pub fn respond(app: &AppHandle, request: &Request<Vec<u8>>) -> Response<Cow<'static, [u8]>> {
    let path = percent_decode_str(request.uri().path())
        .decode_utf8_lossy()
        .into_owned();
    file(app, &path).unwrap_or_else(|| {
        let mut response = Response::new(Cow::Borrowed(&[][..]));
        *response.status_mut() = StatusCode::NOT_FOUND;
        response
    })
}

fn file(app: &AppHandle, path: &str) -> Option<Response<Cow<'static, [u8]>>> {
    let (package, name) = path.trim_start_matches('/').split_once('/')?;
    let (kind, rules) = kind(name)?;
    // The file has to be the one that was checked when the library was read
    let content = app
        .state::<AppState>()
        .package(package)
        .ok()?
        .read(name)
        .ok()?;
    Response::builder()
        .header(header::CONTENT_TYPE, kind)
        .header(header::CONTENT_SECURITY_POLICY, rules)
        .header(header::X_CONTENT_TYPE_OPTIONS, "nosniff")
        .header(header::CACHE_CONTROL, "no-store")
        .body(Cow::Owned(content))
        .ok()
}

/// Content type and rules of a file. Only the toy example and figures are delivered.
fn kind(name: &str) -> Option<(&'static str, &'static str)> {
    match name {
        "toy/index.html" => Some(("text/html; charset=utf-8", PAGE_RULES)),
        _ if Package::is_figure(name) => match name.rsplit_once('.')?.1 {
            "svg" => Some(("image/svg+xml", FIGURE_RULES)),
            "png" => Some(("image/png", FIGURE_RULES)),
            _ => None,
        },
        _ => None,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn only_the_toy_example_and_figures_are_delivered() {
        assert!(kind("toy/index.html").is_some());
        assert_eq!(
            kind("figures/curve.svg").map(|(kind, _)| kind),
            Some("image/svg+xml")
        );
        assert_eq!(
            kind("figures/curve.png").map(|(kind, _)| kind),
            Some("image/png")
        );
        for name in [
            "quiz.json",
            "toy/reference.json",
            "figures/../quiz.json",
            "figures/a/b.svg",
            "figures/.hidden.svg",
            r"figures\..\quiz.svg",
            "../other/figures/a.svg",
            "",
        ] {
            assert!(kind(name).is_none(), "{name}");
        }
    }
}
