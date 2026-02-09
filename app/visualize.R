#!/usr/bin/env Rscript
# ============================================================================
# R Visualization Script for Placement Sentiment Tracker
# Generates static PNG visualizations using ggplot2
# ============================================================================

# Suppress warnings for cleaner output
options(warn = -1)

# ============================================================================
# Install and Load Required Packages
# ============================================================================
required_packages <- c("readr", "ggplot2", "dplyr", "tidyr", "scales")

for (pkg in required_packages) {
  if (!require(pkg, character.only = TRUE, quietly = TRUE)) {
    cat(sprintf("Installing package: %s\n", pkg))
    install.packages(pkg, repos = "https://cloud.r-project.org/", quiet = TRUE)
    library(pkg, character.only = TRUE)
  }
}

# ============================================================================
# Parse Command-Line Arguments
# ============================================================================
args <- commandArgs(trailingOnly = TRUE)

if (length(args) < 2) {
  cat("Usage: Rscript visualize.R <input_csv> <output_directory>\n")
  cat("Example: Rscript visualize.R data/placement_cleaned_for_R.csv app/r_output\n")
  quit(status = 1)
}

input_file <- args[1]
output_dir <- args[2]

# Create output directory if it doesn't exist
if (!dir.exists(output_dir)) {
  dir.create(output_dir, recursive = TRUE)
}

cat(sprintf("Reading data from: %s\n", input_file))
cat(sprintf("Output directory: %s\n", output_dir))

# ============================================================================
# Load and Validate Data
# ============================================================================
tryCatch({
  df <- read_csv(input_file, show_col_types = FALSE)
  cat(sprintf("Loaded %d rows and %d columns\n", nrow(df), ncol(df)))
}, error = function(e) {
  cat(sprintf("ERROR: Failed to read input file: %s\n", e$message))
  quit(status = 1)
})

# Validate required columns
required_cols <- c("Student_ID", "CTC_LPA", "Offer_Status", "Sentiment_Label")
missing_cols <- setdiff(required_cols, names(df))

if (length(missing_cols) > 0) {
  cat(sprintf("ERROR: Missing required columns: %s\n", paste(missing_cols, collapse = ", ")))
  quit(status = 1)
}

# ============================================================================
# Custom ggplot2 Theme
# ============================================================================
custom_theme <- theme_minimal() +
  theme(
    plot.title = element_text(size = 16, face = "bold", hjust = 0.5),
    plot.subtitle = element_text(size = 12, hjust = 0.5, color = "gray40"),
    axis.title = element_text(size = 12, face = "bold"),
    axis.text = element_text(size = 10),
    legend.position = "bottom",
    legend.title = element_text(size = 11, face = "bold"),
    panel.grid.minor = element_blank(),
    plot.background = element_rect(fill = "white", color = NA),
    panel.background = element_rect(fill = "white", color = NA)
  )

# ============================================================================
# Visualization 1: CTC Distribution by Offer Status
# ============================================================================
cat("Generating: CTC Distribution by Offer Status...\n")

p1 <- ggplot(df, aes(x = Offer_Status, y = CTC_LPA, fill = Offer_Status)) +
  geom_boxplot(alpha = 0.7, outlier.shape = 21, outlier.size = 2) +
  geom_jitter(width = 0.2, alpha = 0.3, size = 1) +
  scale_fill_brewer(palette = "Set2") +
  labs(
    title = "CTC Distribution by Offer Status",
    subtitle = sprintf("Based on %d student records", nrow(df)),
    x = "Offer Status",
    y = "CTC (LPA)",
    fill = "Status"
  ) +
  custom_theme +
  theme(axis.text.x = element_text(angle = 0, hjust = 0.5))

ggsave(
  file.path(output_dir, "ctc_by_offer_status.png"),
  plot = p1,
  width = 10,
  height = 6,
  dpi = 300,
  bg = "white"
)

# ============================================================================
# Visualization 2: Sentiment Distribution
# ============================================================================
cat("Generating: Sentiment Distribution...\n")

sentiment_counts <- df %>%
  count(Sentiment_Label) %>%
  mutate(
    percentage = n / sum(n) * 100,
    label = sprintf("%s\n(%d, %.1f%%)", Sentiment_Label, n, percentage)
  )

p2 <- ggplot(sentiment_counts, aes(x = "", y = n, fill = Sentiment_Label)) +
  geom_bar(stat = "identity", width = 1, color = "white", size = 1.5) +
  coord_polar("y", start = 0) +
  geom_text(aes(label = sprintf("%.1f%%", percentage)),
            position = position_stack(vjust = 0.5),
            size = 5, fontface = "bold", color = "white") +
  scale_fill_brewer(palette = "Pastel1") +
  labs(
    title = "Student Sentiment Distribution",
    subtitle = sprintf("Total Students: %d", nrow(df)),
    fill = "Sentiment"
  ) +
  custom_theme +
  theme(
    axis.title = element_blank(),
    axis.text = element_blank(),
    panel.grid = element_blank()
  )

ggsave(
  file.path(output_dir, "sentiment_distribution.png"),
  plot = p2,
  width = 8,
  height = 8,
  dpi = 300,
  bg = "white"
)

# ============================================================================
# Visualization 3: Top Job Domains by Student Count
# ============================================================================
cat("Generating: Top Job Domains...\n")

if ("Job_Domain" %in% names(df)) {
  top_domains <- df %>%
    count(Job_Domain, sort = TRUE) %>%
    head(10) %>%
    mutate(Job_Domain = reorder(Job_Domain, n))
  
  p3 <- ggplot(top_domains, aes(x = Job_Domain, y = n, fill = n)) +
    geom_col(alpha = 0.8) +
    geom_text(aes(label = n), hjust = -0.2, size = 4, fontface = "bold") +
    scale_fill_gradient(low = "#e0f2f7", high = "#0277bd") +
    coord_flip() +
    labs(
      title = "Top 10 Job Domains",
      subtitle = "Number of students per domain",
      x = "Job Domain",
      y = "Number of Students",
      fill = "Count"
    ) +
    custom_theme +
    theme(legend.position = "none") +
    scale_y_continuous(expand = expansion(mult = c(0, 0.15)))
  
  ggsave(
    file.path(output_dir, "top_job_domains.png"),
    plot = p3,
    width = 10,
    height = 7,
    dpi = 300,
    bg = "white"
  )
}

# ============================================================================
# Visualization 4: CTC vs Sentiment
# ============================================================================
cat("Generating: CTC by Sentiment...\n")

p4 <- ggplot(df, aes(x = Sentiment_Label, y = CTC_LPA, fill = Sentiment_Label)) +
  geom_violin(alpha = 0.6, draw_quantiles = c(0.25, 0.5, 0.75)) +
  geom_boxplot(width = 0.2, alpha = 0.8, outlier.alpha = 0.5) +
  scale_fill_manual(values = c(
    "Positive" = "#4caf50",
    "Neutral" = "#ff9800",
    "Negative" = "#f44336"
  )) +
  labs(
    title = "CTC Distribution Across Sentiment Categories",
    subtitle = "Violin plot with embedded boxplot showing quartiles",
    x = "Sentiment Label",
    y = "CTC (LPA)",
    fill = "Sentiment"
  ) +
  custom_theme +
  theme(legend.position = "none")

ggsave(
  file.path(output_dir, "ctc_by_sentiment.png"),
  plot = p4,
  width = 10,
  height = 6,
  dpi = 300,
  bg = "white"
)

# ============================================================================
# Visualization 5: Offer Status Summary
# ============================================================================
cat("Generating: Offer Status Summary...\n")

offer_summary <- df %>%
  count(Offer_Status) %>%
  mutate(
    percentage = n / sum(n) * 100,
    Offer_Status = reorder(Offer_Status, n)
  )

p5 <- ggplot(offer_summary, aes(x = Offer_Status, y = n, fill = Offer_Status)) +
  geom_col(alpha = 0.8, width = 0.7) +
  geom_text(
    aes(label = sprintf("%d\n(%.1f%%)", n, percentage)),
    vjust = -0.5,
    size = 5,
    fontface = "bold"
  ) +
  scale_fill_brewer(palette = "Set1") +
  labs(
    title = "Placement Offer Status Summary",
    subtitle = sprintf("Total Records: %d", nrow(df)),
    x = "Offer Status",
    y = "Number of Students",
    fill = "Status"
  ) +
  custom_theme +
  theme(legend.position = "none") +
  scale_y_continuous(expand = expansion(mult = c(0, 0.15)))

ggsave(
  file.path(output_dir, "offer_status_summary.png"),
  plot = p5,
  width = 10,
  height = 6,
  dpi = 300,
  bg = "white"
)

# ============================================================================
# Visualization 6: CTC Distribution Histogram
# ============================================================================
cat("Generating: CTC Distribution Histogram...\n")

p6 <- ggplot(df, aes(x = CTC_LPA)) +
  geom_histogram(aes(y = after_stat(density)), bins = 30, fill = "#2196f3", alpha = 0.7, color = "white") +
  geom_density(color = "#d32f2f", size = 1.2) +
  labs(
    title = "CTC Distribution with Density Curve",
    subtitle = sprintf("Mean: %.2f LPA | Median: %.2f LPA", mean(df$CTC_LPA), median(df$CTC_LPA)),
    x = "CTC (LPA)",
    y = "Density"
  ) +
  custom_theme +
  scale_x_continuous(labels = comma)

ggsave(
  file.path(output_dir, "ctc_distribution.png"),
  plot = p6,
  width = 10,
  height = 6,
  dpi = 300,
  bg = "white"
)

# ============================================================================
# Generate Summary Statistics File
# ============================================================================
cat("Generating summary statistics...\n")

summary_stats <- list(
  total_students = nrow(df),
  avg_ctc = mean(df$CTC_LPA),
  median_ctc = median(df$CTC_LPA),
  max_ctc = max(df$CTC_LPA),
  min_ctc = min(df$CTC_LPA),
  offer_status = table(df$Offer_Status),
  sentiment_distribution = table(df$Sentiment_Label)
)

summary_file <- file.path(output_dir, "summary_stats.txt")
sink(summary_file)
cat("="*60, "\n")
cat("PLACEMENT DATA SUMMARY STATISTICS\n")
cat("="*60, "\n\n")
cat(sprintf("Total Students: %d\n", summary_stats$total_students))
cat(sprintf("Average CTC: %.2f LPA\n", summary_stats$avg_ctc))
cat(sprintf("Median CTC: %.2f LPA\n", summary_stats$median_ctc))
cat(sprintf("Max CTC: %.2f LPA\n", summary_stats$max_ctc))
cat(sprintf("Min CTC: %.2f LPA\n\n", summary_stats$min_ctc))
cat("Offer Status Distribution:\n")
print(summary_stats$offer_status)
cat("\nSentiment Distribution:\n")
print(summary_stats$sentiment_distribution)
cat("\n", "="*60, "\n")
sink()

# ============================================================================
# Completion Message
# ============================================================================
cat("\n")
cat("="*60, "\n")
cat("R VISUALIZATION GENERATION COMPLETE\n")
cat("="*60, "\n")
cat(sprintf("Output directory: %s\n", output_dir))
cat("Generated files:\n")
cat("  - ctc_by_offer_status.png\n")
cat("  - sentiment_distribution.png\n")
cat("  - top_job_domains.png\n")
cat("  - ctc_by_sentiment.png\n")
cat("  - offer_status_summary.png\n")
cat("  - ctc_distribution.png\n")
cat("  - summary_stats.txt\n")
cat("="*60, "\n")
cat("SUCCESS: All visualizations generated successfully!\n")
