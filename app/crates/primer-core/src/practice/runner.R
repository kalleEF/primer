# Runs the code cells of an R practice for Primer.
#
# Primer starts this script once and keeps it running, so all cells share one R session, as in a
# console. Every line on standard input is a command. Every result is one line on standard output:
# a marker followed by JSON. What the code prints goes to a file, which Primer reads while the code
# is still running. The script needs base R only.
#
# The web app runs R inside the browser. There, a script cannot wait for input, and nobody can read a
# file while R is working. The page therefore enters each command at the prompt of R, as a call of the
# function in getOption("primer"), and the code prints to standard output, between the reports.
#
# The script starts in the exchange folder, which receives code, plots and printed text. The file
# folder.txt names the working folder of the learner. Reading the path from a file avoids trouble
# with spaces and special characters on the command line.
#
# Commands
#   run CELL WIDTH HEIGHT AREA ORIGIN TEXT
#                      run the file CELL.R of the exchange folder; size of plots in inches; AREA is
#                      "shared" (the common workspace) or "own" (a separate one); ORIGIN is
#                      "delivered" or "changed" by the learner; printed text goes to the file TEXT
#   values CELL        calculate the expressions in CELL.values, one per line, after a run
#   packages A,B       report the installed versions
#   install A,B TEXT   install packages from CRAN; printed text goes to the file TEXT
#
# The functions below look up all names in base R. The learner can therefore define an own function
# called `file` or `paste0` without breaking them.

local(envir = new.env(parent = baseenv()), {
  exchange <- normalizePath(getwd(), winslash = "/")
  setwd(readLines("folder.txt", n = 1L, encoding = "UTF-8", warn = FALSE))
  folder <- normalizePath(getwd(), winslash = "/")
  screen <- stdout()
  in_browser <- R.version$os == "emscripten"

  # ---- Reports to Primer -------------------------------------------------------------------------

  # Turns an R value into JSON. Text is written in ASCII, so the encoding of the console is irrelevant.
  json <- function(value) {
    if (is.list(value)) {
      parts <- vapply(value, json, "", USE.NAMES = FALSE)
      if (is.null(names(value))) return(paste0("[", paste(parts, collapse = ","), "]"))
      named <- paste0(vapply(names(value), json, ""), ":", parts)
      return(paste0("{", paste(named, collapse = ","), "}"))
    }
    if (length(value) == 0L || (length(value) == 1L && is.na(value))) return("null")
    if (is.logical(value)) return(if (value) "true" else "false")
    if (is.numeric(value)) return(sprintf("%.17g", value))
    json_text(paste(value, collapse = "\n"))
  }

  json_text <- function(text) {
    codes <- utf8ToInt(iconv(enc2utf8(text), "UTF-8", "UTF-8", sub = "?"))
    characters <- intToUtf8(codes, multiple = TRUE)
    short <- codes < 32L | codes == 34L | codes == 92L | (codes > 126L & codes < 65536L)
    characters[short] <- sprintf("\\u%04x", codes[short])
    long <- codes >= 65536L
    rest <- codes[long] - 65536L
    characters[long] <- sprintf("\\u%04x\\u%04x", 55296L + rest %/% 1024L, 56320L + rest %% 1024L)
    paste0("\"", paste(characters, collapse = ""), "\"")
  }

  # Reports have to reach Primer directly while printed text goes to the file
  send <- function(type, ...) {
    line <- paste0("@primer ", json(list(type = type, ...)), "\n")
    if (redirected()) {
      sink()
      on.exit(sink(printed))
    }
    # In the browser, printed text can stand before the report on the same line
    cat(if (in_browser) "\n", line, sep = "", file = screen)
    flush(screen)
  }

  # ---- Printed text ------------------------------------------------------------------------------

  printed <- NULL    # connection that receives everything the code prints; stays empty in the browser
  text_file <- NULL  # its file

  redirected <- function() !is.null(printed) && sink.number() > 0L

  open_text <- function(name) {
    if (in_browser) return(invisible())
    text_file <<- file.path(exchange, name)
    printed <<- file(text_file, open = "w", encoding = "UTF-8")
    sink(printed)
  }

  # Tells Primer how much text belongs in front of the next report
  report_text <- function() {
    if (is.null(printed)) return(invisible())
    flush(printed)
    send("printed", size = file.size(text_file))
  }

  close_text <- function() {
    report_text()
    while (sink.number() > 0L) sink()
    if (!is.null(printed)) close(printed)
    printed <<- NULL
  }

  # ---- Plots -------------------------------------------------------------------------------------

  open_png <- grDevices::png  # stays usable while code is running

  # Opens a device when the code draws the first time. Files are named after the cell.
  prepare_plots <- function(cell, width, height) {
    unlink(plot_files(cell))
    count <- 0L
    # A percent sign in the path would count as a place for the page number
    place <- gsub("%", "%%", exchange, fixed = TRUE)
    options(device = function(...) {
      count <<- count + 1L
      open_png(
        filename = paste0(place, "/", cell, sprintf(".plot%02d", count), "-%02d.png"),
        width = width, height = height, units = "in", res = 192,
        type = if (capabilities("cairo")) "cairo" else getOption("bitmapType")
      )
    })
  }

  plot_files <- function(cell) {
    names <- list.files(exchange, pattern = "\\.png$")
    names <- sort(names[startsWith(names, paste0(cell, ".plot"))])
    file.path(exchange, names)
  }

  report_plots <- function(cell) {
    grDevices::graphics.off()
    for (file in plot_files(cell)) if (file.size(file) > 0) send("plot", file = basename(file))
  }

  # ---- Second barrier ----------------------------------------------------------------------------

  # The rules for packages forbid code that starts programs, uses the network or writes files. No list
  # of names is complete, so the functions behind them refuse their work while code is running.

  no_programs <- "A practice starts no other programs."
  no_network <- "A practice uses no network. Its data are already here."
  no_files <- paste(
    "The code of a practice writes only in its own folder. To save a result elsewhere, use the step for",
    "your own data or a copy for RStudio."
  )
  originals <- list()  # functions before they were replaced, by package and name

  # Replaces functions of a package by what `guard` makes of them
  replace <- function(package, names, guard) {
    space <- if (package == "base") baseenv() else asNamespace(package)
    attached <- paste0("package:", package)
    places <- c(space, if (attached %in% search()) as.environment(attached))
    for (name in names[vapply(names, exists, NA, envir = space, inherits = FALSE)]) {
      key <- paste0(package, "::", name)
      if (is.null(originals[[key]])) originals[[key]] <<- get(name, envir = space)
      guarded <- guard(originals[[key]])
      for (place in places) bind(place, name, guarded)
    }
  }

  bind <- function(place, name, value) {
    locked <- bindingIsLocked(name, place)
    if (locked) unlockBinding(name, place)
    assign(name, value, envir = place)
    if (locked) lockBinding(name, place)
  }

  refusal <- function(reason) {
    function(original) function(...) stop(reason, call. = FALSE)
  }

  # Whether files lie in the folder of the practice or among the temporary files of R
  is_inside <- function(paths) {
    places <- normalizePath(c(folder, exchange, tempdir()), winslash = "/")
    within <- function(path) any(startsWith(paste0(resolve(path), "/"), paste0(places, "/")))
    all(vapply(paths, within, NA))
  }

  # Complete path of a file that may not exist yet. Only what exists can be resolved by R.
  resolve <- function(path) {
    path <- path.expand(path)
    if (!grepl("^([/\\\\]|[A-Za-z]:)", path)) path <- file.path(getwd(), path)
    new <- character()
    while (!file.exists(path) && dirname(path) != path) {
      new <- c(basename(path), new)
      path <- dirname(path)
    }
    if (".." %in% new) return("")
    paste(c(normalizePath(path, winslash = "/", mustWork = FALSE), new), collapse = "/")
  }

  # A connection that is not opened at once can be used for writing later
  connection_guard <- function(strict) {
    function(original) {
      force(original)
      function(description = "", open = "", ...) {
        if (grepl("^(https?|ftps?)://", description)) stop(no_network, call. = FALSE)
        reads <- startsWith(open, "r") && !grepl("+", open, fixed = TRUE)
        private <- !reads || startsWith(description, "clipboard")
        if (strict && private && nzchar(description) && !is_inside(description)) {
          stop(no_files, call. = FALSE)
        }
        original(description, open, ...)
      }
    }
  }

  # Other texts among the arguments, such as "cairo", count as names in the folder and do no harm
  path_guard <- function(original) {
    force(original)
    function(...) {
      texts <- unlist(Filter(is.character, list(...)))
      if (!is_inside(texts)) stop(no_files, call. = FALSE)
      original(...)
    }
  }

  fwrite_guard <- function(original) {
    force(original)
    function(x, file = "", ...) {
      if (nzchar(file) && !is_inside(file)) stop(no_files, call. = FALSE)
      original(x, file, ...)
    }
  }

  # `strict` holds for code as the package delivers it. Learners may write files with their own code.
  strict_now <- FALSE

  raise_barrier <- function(strict) {
    strict_now <<- strict
    programs <- c("system", "system2", "shell", "shell.exec", "pipe")
    network <- c("url", "socketConnection", "serverSocket", "curlGetHeaders")
    replace("base", programs, refusal(no_programs))
    replace("base", network, refusal(no_network))
    replace("utils", c("download.file", "url.show", "make.socket", "nsl"), refusal(no_network))
    replace("base", "closeAllConnections", refusal("This would cut the line between R and Primer."))
    replace("base", c("file", "gzfile", "bzfile", "xzfile"), connection_guard(strict))
    if (!strict) return(invisible())
    replace("base", guard = path_guard, names = c(
      "unlink", "file.remove", "file.rename", "file.copy", "file.create", "file.append",
      "file.symlink", "file.link", "dir.create", "Sys.chmod"
    ))
    replace("grDevices", guard = path_guard, names = c(
      "pdf", "png", "jpeg", "tiff", "bmp", "svg", "cairo_pdf", "cairo_ps", "postscript", "xfig"
    ))
    if (isNamespaceLoaded("data.table")) guard_data_table()
  }

  # The package is usually loaded by the first cell, when the barrier is already in place
  guard_data_table <- function(...) {
    if (strict_now) replace("data.table", "fwrite", fwrite_guard)
  }
  setHook(packageEvent("data.table", "onLoad"), guard_data_table)

  lower_barrier <- function() {
    strict_now <<- FALSE
    for (key in names(originals)) {
      parts <- strsplit(key, "::", fixed = TRUE)[[1]]
      replace(parts[1], parts[2], guard = identity)
    }
    originals <<- list()
  }

  # ---- Running code ------------------------------------------------------------------------------

  area <- globalenv()  # place of the objects of the last cell

  # A table is not printed after `d[, x := 1]`. data.table recognises this situation in a console and
  # when a function called `source` prints the value, so the name of this function matters.
  source <- function(value) print(value)

  run_expression <- function(expression) {
    withCallingHandlers(
      {
        result <- withVisible(eval(expression, envir = area))
        if (result$visible) source(result$value)
      },
      message = function(condition) {
        report_text()
        send("message", text = sub("\n$", "", conditionMessage(condition)))
        tryInvokeRestart("muffleMessage")
      },
      warning = function(condition) {
        report_text()
        send("warning", text = describe("Warning", condition))
        tryInvokeRestart("muffleWarning")
      }
    )
    NULL
  }

  # Text as in the console, without the calls of this script
  describe <- function(kind, condition) {
    call <- conditionCall(condition)
    call <- if (is.null(call)) "" else trimws(deparse(call, nlines = 1L)[1])
    own <- "^(eval|withVisible|withCallingHandlers|doTryCatch|tryCatch|run_expression|parse|original)\\("
    place <- if (call == "" || grepl(own, call)) "" else paste0(" in ", call)
    paste0(kind, place, ": ", conditionMessage(condition))
  }

  read_code <- function(file) {
    lines <- readLines(file.path(exchange, file), encoding = "UTF-8", warn = FALSE)
    parse(text = lines, keep.source = FALSE, encoding = "UTF-8")
  }

  # The content of the common workspace. An index that data.table adds while it reads does not count.
  workspace <- function() {
    names <- setdiff(ls(globalenv(), all.names = TRUE), ".Random.seed")
    content <- lapply(names, function(name) {
      value <- get(name, envir = globalenv())
      if (inherits(value, "data.table")) attr(value, "index") <- NULL
      serialize(value, NULL, xdr = FALSE)
    })
    names(content) <- names
    content
  }

  run <- function(cell, width, height, own_area, delivered, text) {
    code <- tryCatch(read_code(paste0(cell, ".R")), error = identity)
    if (inherits(code, "error")) {
      message <- sub("^<text>:([0-9]+):[0-9]+:", "Error in line \\1:", conditionMessage(code))
      send("error", text = message)
      return(send("done", ok = FALSE, touched = FALSE))
    }
    area <<- if (own_area) new.env(parent = globalenv()) else globalenv()
    before <- workspace()
    prepare_plots(cell, width, height)
    open_text(text)
    raise_barrier(strict = delivered)
    problem <- NULL
    for (expression in as.list(code)) {
      problem <- tryCatch(run_expression(expression), error = identity)
      if (!is.null(problem)) break
    }
    lower_barrier()
    close_text()
    if (!is.null(problem)) send("error", text = describe("Error", problem))
    report_plots(cell)
    touched <- !identical(before, workspace()[names(before)])
    send("done", ok = is.null(problem), touched = touched)
  }

  # ---- Values for the check of a task ------------------------------------------------------------

  calculate <- function(line) {
    tryCatch(
      {
        value <- suppressWarnings(eval(parse(text = line), envir = new.env(parent = area)))
        if (!is.numeric(value) || length(value) != 1L) stop("The result is not a single number.")
        if (!is.finite(value)) stop("The result is missing or infinite.")
        list(value = as.numeric(value))
      },
      error = function(condition) list(problem = conditionMessage(condition))
    )
  }

  values <- function(cell) {
    file <- file.path(exchange, paste0(cell, ".values"))
    lines <- readLines(file, encoding = "UTF-8", warn = FALSE)
    raise_barrier(strict = TRUE)
    results <- lapply(lines, calculate)
    lower_barrier()
    send("values", values = unname(results))
  }

  # ---- Packages ----------------------------------------------------------------------------------

  packages <- function(names) {
    version <- function(name) {
      if (nzchar(system.file(package = name))) as.character(utils::packageVersion(name)) else NA
    }
    send("packages", versions = sapply(names, version, simplify = FALSE))
  }

  # file.access() is not reliable on Windows, so a folder is created for a test, as R does itself
  is_writable <- function(library) {
    test <- file.path(library, paste0("_test_", Sys.getpid()))
    created <- dir.exists(library) && dir.create(test, showWarnings = FALSE)
    unlink(test, recursive = TRUE)
    created
  }

  install <- function(names, text) {
    open_text(text)
    area <<- globalenv()
    problem <- tryCatch(
      {
        library <- .libPaths()[1]
        if (!is_writable(library)) {
          # The common library is protected, so the personal one is used, as RStudio does
          library <- strsplit(Sys.getenv("R_LIBS_USER"), .Platform$path.sep, fixed = TRUE)[[1]][1]
          dir.create(library, recursive = TRUE, showWarnings = FALSE)
          .libPaths(c(library, .libPaths()))
        }
        run_expression(bquote(utils::install.packages(
          .(names), lib = .(library), repos = "https://cloud.r-project.org", quiet = TRUE
        )))
      },
      error = identity
    )
    close_text()
    if (!is.null(problem)) send("error", text = describe("Error", problem))
    packages(names)
    send("done", ok = is.null(problem), touched = FALSE)
  }

  # ---- Commands ----------------------------------------------------------------------------------

  options(width = 96, max.print = 5000, menu.graphics = FALSE, help_type = "text")
  if (identical(unname(getOption("repos")["CRAN"]), "@CRAN@")) {
    options(repos = c(CRAN = "https://cloud.r-project.org"))
  }
  send("ready", version = paste(R.version$major, R.version$minor, sep = "."), home = R.home())

  # A failure of this script itself must not end the session
  protect <- function(work) {
    tryCatch(work, error = function(condition) {
      lower_barrier()
      while (sink.number() > 0L) sink()
      printed <<- NULL
      send("error", text = paste("Primer could not follow this code.", conditionMessage(condition)))
      send("done", ok = FALSE, touched = TRUE)
    })
  }

  carry_out <- function(line) {
    words <- strsplit(line, " ", fixed = TRUE)[[1]]
    list_of <- function(text) strsplit(text, ",", fixed = TRUE)[[1]]
    protect(switch(words[1],
      run = run(
        words[2], as.numeric(words[3]), as.numeric(words[4]),
        own_area = words[5] == "own", delivered = words[6] == "delivered", text = words[7]
      ),
      values = values(words[2]),
      packages = packages(list_of(words[2])),
      install = install(list_of(words[2]), words[3])
    ))
    invisible()
  }

  if (in_browser) {
    # The page would wait for an R that has ended
    stay <- function(...) {
      stop("R stays open here. \"Restart R\" at the top of the page empties it.", call. = FALSE)
    }
    for (name in c("q", "quit")) bind(baseenv(), name, stay)
    options(primer = carry_out)
  } else {
    input <- file("stdin", open = "r")
    repeat {
      line <- readLines(input, n = 1L, warn = FALSE)
      if (length(line) == 0L) break
      carry_out(line)
    }
  }
})
