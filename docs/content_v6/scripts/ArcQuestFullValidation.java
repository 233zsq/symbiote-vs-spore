// Validate every full-v6 Arc Quest JSON under docs/content_v6/arc_quest_v6/ against real Arc Quest 1.0.9 specs.
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;
import java.util.stream.Collectors;
import org.arcadia.arc_quest.dialogue.spec.io.DialogueSpecJsonReader;
import org.arcadia.arc_quest.dialogue.spec.validate.DialogueSpecValidator;
import org.arcadia.arc_quest.guide.api.GuideCategories;
import org.arcadia.arc_quest.guide.spec.io.GuideSpecJsonReader;
import org.arcadia.arc_quest.guide.spec.validate.GuideSpecValidator;
import org.arcadia.arc_quest.quest.api.ObjectiveType;
import org.arcadia.arc_quest.quest.api.QuestCategory;
import org.arcadia.arc_quest.quest.spec.io.QuestSpecJsonReader;
import org.arcadia.arc_quest.quest.spec.validate.QuestSpecValidator;

class ArcQuestFullValidation {
    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            throw new IllegalArgumentException("Expected arc_quest datapack dir");
        }
        // Trigger lazy built-in registries without starting Forge.
        if (QuestCategory.ARCHON == null || QuestCategory.ADVENTURE == null
            || ObjectiveType.CUSTOM == null || GuideCategories.BASICS == null || GuideCategories.QUEST == null) {
            throw new AssertionError("Built-in registries unavailable");
        }

        Path root = Path.of(args[0]);
        var dIds = new HashSet<String>();
        var qIds = new HashSet<String>();
        var gIds = new HashSet<String>();
        var referencedGuides = new HashSet<String>();

        List<Path> dlgFiles;
        try (var s = Files.list(root.resolve("dialogues"))) {
            dlgFiles = s.filter(p -> p.toString().endsWith(".json")).sorted().collect(Collectors.toList());
        }
        for (var file : dlgFiles) {
            var spec = DialogueSpecJsonReader.read(Files.readString(file));
            var report = new DialogueSpecValidator().validate(spec);
            if (report.hasErrors() || !dIds.add(spec.id)) {
                for (var iss : report.getIssues()) {
                    System.err.println("DIALOGUE ERROR " + file.getFileName() + " " + iss.severity + " " + iss.path + " " + iss.message);
                }
                throw new AssertionError("Dialogue validation failed: " + file);
            }
            var nodeMap = new java.util.HashMap<String, org.arcadia.arc_quest.dialogue.spec.DialogueNodeSpec>();
            for (var n : spec.nodes) {
                if ("narr".equals(n.speaker != null ? n.speaker.value : null)) {
                    throw new AssertionError("Placeholder speaker 'narr' in " + spec.id);
                }
                nodeMap.put(n.nodeId, n);
            }
            var seen = new HashSet<String>();
            var queue = new java.util.ArrayDeque<String>();
            queue.add(spec.startNodeId);
            while (!queue.isEmpty()) {
                var cur = queue.poll();
                if (!seen.add(cur)) continue;
                var node = nodeMap.get(cur);
                if (node == null) throw new AssertionError("Missing node " + cur + " in " + spec.id);
                if (node.choices != null) {
                    for (var ch : node.choices) {
                        if (ch.nextNodeId != null && !ch.nextNodeId.isBlank()) {
                            queue.add(ch.nextNodeId);
                        }
                    }
                }
            }
            if (seen.size() != spec.nodes.size()) {
                throw new AssertionError("Unreachable dialogue nodes in " + spec.id + ": seen=" + seen.size() + " total=" + spec.nodes.size());
            }
        }

        List<Path> guideFiles;
        try (var s = Files.list(root.resolve("guides"))) {
            guideFiles = s.filter(p -> p.toString().endsWith(".json")).sorted().collect(Collectors.toList());
        }
        for (var file : guideFiles) {
            var spec = GuideSpecJsonReader.read(Files.readString(file));
            var report = new GuideSpecValidator().validate(spec);
            if (report.hasErrors() || !gIds.add(spec.id) || spec.pages.isEmpty()) {
                for (var iss : report.getIssues()) {
                    System.err.println("GUIDE ERROR " + file.getFileName() + " " + iss.severity + " " + iss.path + " " + iss.message);
                }
                throw new AssertionError("Guide validation failed: " + file);
            }
        }

        List<Path> questFiles;
        try (var s = Files.list(root.resolve("quests"))) {
            questFiles = s.filter(p -> p.toString().endsWith(".json")).sorted().collect(Collectors.toList());
        }
        for (var file : questFiles) {
            var spec = QuestSpecJsonReader.read(Files.readString(file));
            var report = new QuestSpecValidator().validate(spec);
            if (report.hasErrors() || !qIds.add(spec.id) || (spec.completionRewards != null && !spec.completionRewards.isEmpty())) {
                for (var iss : report.getIssues()) {
                    System.err.println("QUEST ERROR " + file.getFileName() + " " + iss.severity + " " + iss.path + " " + iss.message);
                }
                throw new AssertionError("Quest validation failed: " + file);
            }
            for (var ph : spec.phases) {
                if (ph.guidesToGrantOnComplete != null) {
                    referencedGuides.addAll(ph.guidesToGrantOnComplete);
                }
            }
        }

        for (var gid : referencedGuides) {
            if (!gIds.contains(gid)) {
                throw new AssertionError("Quest references missing guide: " + gid);
            }
        }

        System.out.println("PASS ArcQuestFullValidation: dialogues=" + dIds.size() + " quests=" + qIds.size() + " guides=" + gIds.size() + " refs=" + referencedGuides.size());
    }
}
