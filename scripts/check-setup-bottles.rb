# Run with the pinned Homebrew Ruby, before installing any formula.
require "json"

metadata, lock, profile, closure = ARGV
abort "Expected metadata, version lock, profile and dependency closure" unless closure
formulae = JSON.parse(File.read(metadata)).fetch("formulae")
by_name = formulae.to_h { |f| [f.fetch("name"), f] }
names = File.readlines(closure, chomp: true).reject(&:empty?).sort
abort "Formula metadata does not cover the dependency closure" unless by_name.keys.sort == names

File.foreach(lock) do |line|
  next if line.strip.empty? || line.start_with?("#")
  group, name, expected = line.split
  next unless group == "common" || profile == "gui"
  f = by_name.fetch(name)
  actual = f.fetch("versions").fetch("stable")
  revision = f.fetch("revision")
  actual += "_#{revision}" if revision.positive?
  abort "Version mismatch: #{name}: #{actual}, expected #{expected}" unless actual == expected
end

formulae.each do |f|
  abort "Unexpected tap for #{f.fetch('name')}" unless f.fetch("tap") == "homebrew/core"
  files = f.dig("bottle", "stable", "files") || {}
  bottle = files["arm64_golden_gate"] || files["all"]
  abort "No macOS 27 arm64/all bottle for #{f.fetch('name')}" unless bottle
  abort "Missing bottle hash" unless bottle.fetch("sha256").match?(/\A[0-9a-f]{64}\z/)
end
puts "Checked #{formulae.length} formula versions/bottle records before installation."
