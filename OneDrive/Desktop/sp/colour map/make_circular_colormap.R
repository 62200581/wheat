library(readxl)
library(dplyr)
library(tidyr)
library(circlize)

infile <- "c:/Users/user/OneDrive/Desktop/sp/colour map/colurmap.xlsx"
out_dir <- "c:/Users/user/OneDrive/Desktop/sp/figures"
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)

if (!requireNamespace("circlize", quietly = TRUE)) {
  install.packages("circlize", repos = "https://cloud.r-project.org")
}

# Read first sheet
df <- read_excel(infile, sheet = 1)

# Clean labels: amino acid names are in 2nd column
aa_name <- as.character(df[[2]])
aa_name <- trimws(aa_name)
aa_name[aa_name == ""] <- NA

# Keep numeric signal columns only (from 3rd onward)
mat_df <- df[, 3:ncol(df)]
mat <- as.matrix(mat_df)
mode(mat) <- "numeric"

# Remove rows with missing amino acid names
keep <- !is.na(aa_name)
mat <- mat[keep, , drop = FALSE]
aa_name <- aa_name[keep]
rownames(mat) <- aa_name

# Z-score by row for clearer color contrast
row_z <- t(scale(t(mat), center = TRUE, scale = TRUE))
row_z[!is.finite(row_z)] <- 0

# Color mapping
col_fun <- colorRamp2(c(-2, 0, 2), c("#2166AC", "#F7F7F7", "#B2182B"))

draw_circle <- function(outfile, width = 10, height = 10, type = c("pdf", "png")) {
  type <- match.arg(type)
  if (type == "pdf") {
    pdf(outfile, width = width, height = height)
  } else {
    png(outfile, width = 3000, height = 3000, res = 300)
  }

  circos.clear()
  circos.par(start.degree = 90, gap.degree = 2, track.margin = c(0.01, 0.01))

  circos.heatmap(
    row_z,
    col = col_fun,
    cluster = TRUE,
    dend.side = "inside",
    dend.track.height = 0.12,
    rownames.side = "outside",
    rownames.cex = 0.45,
    rownames.col = "black",
    bg.border = NA
  )

  title("Circular Color Map (row z-score)")
  dev.off()
  circos.clear()
}

pdf_out <- file.path(out_dir, "Circular_colormap.pdf")
png_out <- file.path(out_dir, "Circular_colormap.png")

draw_circle(pdf_out, type = "pdf")
draw_circle(png_out, type = "png")

message("Saved: ", pdf_out)
message("Saved: ", png_out)
