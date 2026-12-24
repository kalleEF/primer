# Runs the code cells of an R practice for Primer.
#
# Primer starts this script once and keeps it running, so all cells share one R session, as in a
# console. Every line on standard input is a command. Every result is one line on standard output:
# a marker followed by JSON. The script needs base R only and hides its own functions, so the
# learner finds an empty workspace.
#
# The script starts in the exchange folder, which receives code, plots and printed text. The file
# folder.txt names the working folder of the learner. Reading the path from a file avoids trouble
# with spaces and special characters on the command line.
#
# Commands
#   run CELL WIDTH HEIGHT   run the file CELL.R of the exchange folder, size of plots in inches
#   values CELL             calculate the expressions in CELL.values, one per line
#   packages A,B            report the installed versions
#   install A,B             install packages from CRAN

local({
  exchange <- normalizePath(getwd(), winslash = "/")
  setwd(readLines("folder.txt", n = 1L, encoding = "UTF-8", warn = FALSE))
  screen <- stdout()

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

  send <- function(type, ...) {
    cat("@primer ", json(list(type = type, ...)), "\n", sep = "", file = screen)
    flush(screen)
  }

  # ---- Printed text ------------------------------------------------------------------------------

  text_file <- file.path(exchange, "printed.txt")
  text_limit <- 200000  # bytes per cell; more would only slow the window down
  printed <- NULL       # connection that receives everything the code prints
  reported <- 0         # number of bytes that were passed on

  open_text <- function() {
    printed <<- file(text_file, open = "w", encoding = "UTF-8")
    reported <<- 0
    sink(printed)
  }

  # Passes on what was printed since the last call
  report_text <- function() {
    flush(printed)
    size <- file.size(text_file)
    if (is.na(size) || size <= reported || reported >= text_limit) return(invisible())
    reader <- file(text_file, open = "rb")
    on.exit(close(reader))
    seek(reader, reported)
    bytes <- readBin(reader, "raw", n = min(size, text_limit) - reported)
    text <- rawToChar(bytes[bytes != as.raw(0)])
    Encoding(text) <- "UTF-8"
    text <- gsub("\r\n", "\n", text, fixed = TRUE)
    text <- gsub("\033\\[[0-9;]*[A-Za-z]", "", text)
    outside_sink(send("text", text = text))
    if (size > text_limit) outside_sink(send("message", text = "The rest of the output was cut."))
    reported <<- size
    invisible()
  }

  # Reports have to reach Primer directly while printed text goes to the file
  outside_sink <- function(report) {
    sink()
    on.exit(sink(printed))
    force(report)
  }

  close_text <- function() {
    report_text()
    while (sink.number() > 0L) sink()
    close(printed)
    unlink(text_file)
  }

  # ---- Plots -------------------------------------------------------------------------------------

  # Opens a device when the code draws the first time. Files are named after the cell.
  prepare_plots <- function(cell, width, height) {
    unlink(plot_files(cell))
    count <- 0L
    options(device = function(...) {
      count <<- count + 1L
      grDevices::png(
        filename = file.path(exchange, sprintf("%s.plot%02d-%%02d.png", cell, count)),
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

  # ---- Running code ------------------------------------------------------------------------------

  # A table is not printed after `d[, x := 1]`. data.table recognises this situation in a console and
  # when a function called `source` prints the value, so the name of this function matters.
  source <- function(value) print(value)

  run_expression <- function(expression) {
    withCallingHandlers(
      {
        result <- withVisible(eval(expression, envir = globalenv()))
        if (result$visible) source(result$value)
      },
      message = function(condition) {
        report_text()
        outside_sink(send("message", text = sub("\n$", "", conditionMessage(condition))))
        tryInvokeRestart("muffleMessage")
      },
      warning = function(condition) {
        report_text()
        outside_sink(send("warning", text = describe("Warning", condition)))
        tryInvokeRestart("muffleWarning")
      }
    )
    NULL
  }

  # Text as in the console, without the calls of this script
  describe <- function(kind, condition) {
    call <- conditionCall(condition)
    call <- if (is.null(call)) "" else trimws(deparse(call, nlines = 1L)[1])
    own <- "^(eval|withVisible|withCallingHandlers|doTryCatch|tryCatch|run_expression|parse)\\("
    place <- if (call == "" || grepl(own, call)) "" else paste0(" in ", call)
    paste0(kind, place, ": ", conditionMessage(condition))
  }

  read_code <- function(file) {
    lines <- readLines(file.path(exchange, file), encoding = "UTF-8", warn = FALSE)
    parse(text = lines, keep.source = FALSE, encoding = "UTF-8")
  }

  run <- function(cell, width, height) {
    code <- tryCatch(read_code(paste0(cell, ".R")), error = identity)
    if (inherits(code, "error")) {
      message <- sub("^<text>:([0-9]+):[0-9]+:", "Error in line \\1:", conditionMessage(code))
      send("error", text = message)
      return(send("done", ok = FALSE))
    }
    prepare_plots(cell, width, height)
    open_text()
    problem <- NULL
    for (expression in as.list(code)) {
      problem <- tryCatch(run_expression(expression), error = identity)
      if (!is.null(problem)) break
      report_text()
    }
    close_text()
    if (!is.null(problem)) send("error", text = describe("Error", problem))
    report_plots(cell)
    send("done", ok = is.null(problem))
  }

  # ---- Values for the check of a task ------------------------------------------------------------

  calculate <- function(line) {
    tryCatch(
      {
        value <- suppressWarnings(eval(parse(text = line), envir = new.env(parent = globalenv())))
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
    send("values", values = unname(lapply(lines, calculate)))
  }

  # ---- Packages ----------------------------------------------------------------------------------

  packages <- function(names) {
    version <- function(name) {
      if (nzchar(system.file(package = name))) as.character(utils::packageVersion(name)) else NA
    }
    send("packages", versions = sapply(names, version, simplify = FALSE))
  }

  install <- function(names) {
    open_text()
    problem <- tryCatch(
      {
        folder <- .libPaths()[1]
        if (file.access(folder, 2) != 0L) {
          # The common library is protected, so the personal one is used, as RStudio does
          folder <- strsplit(Sys.getenv("R_LIBS_USER"), .Platform$path.sep, fixed = TRUE)[[1]][1]
          dir.create(folder, recursive = TRUE, showWarnings = FALSE)
          .libPaths(c(folder, .libPaths()))
        }
        run_expression(bquote(utils::install.packages(
          .(names), lib = .(folder), repos = "https://cloud.r-project.org", quiet = TRUE
        )))
      },
      error = identity
    )
    close_text()
    if (!is.null(problem)) send("error", text = describe("Error", problem))
    packages(names)
    send("done", ok = is.null(problem))
  }

  # ---- Commands ----------------------------------------------------------------------------------

  options(width = 96, max.print = 5000, menu.graphics = FALSE, help_type = "text")
  if (identical(unname(getOption("repos")["CRAN"]), "@CRAN@")) {
    options(repos = c(CRAN = "https://cloud.r-project.org"))
  }
  send("ready", version = paste(R.version$major, R.version$minor, sep = "."), home = R.home())

  input <- file("stdin", open = "r")
  repeat {
    line <- readLines(input, n = 1L, warn = FALSE)
    if (length(line) == 0L) break
    words <- strsplit(line, " ", fixed = TRUE)[[1]]
    list_of <- function(text) strsplit(text, ",", fixed = TRUE)[[1]]
    switch(words[1],
      run = run(words[2], as.numeric(words[3]), as.numeric(words[4])),
      values = values(words[2]),
      packages = packages(list_of(words[2])),
      install = install(list_of(words[2]))
    )
  }
})
