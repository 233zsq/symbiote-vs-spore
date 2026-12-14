// Read the sample with the original release's public data APIs. Does not start Forge.
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import org.arcadia.arc_quest.dialogue.spec.io.DialogueSpecJsonReader;
import org.arcadia.arc_quest.dialogue.spec.validate.DialogueSpecValidator;
import org.arcadia.arc_quest.quest.spec.io.QuestSpecJsonReader;
import org.arcadia.arc_quest.quest.spec.validate.QuestSpecValidator;
import org.arcadia.arc_quest.quest.api.ObjectiveType;
import org.arcadia.arc_quest.quest.api.QuestCategory;

class ArcQuestValidation {
    public static void main(String[] args) throws Exception {
        // Without Forge startup these built-ins are lazily registered on their first use.
        if (QuestCategory.ARCHON == null || ObjectiveType.CUSTOM == null)
            throw new AssertionError("Built-in registries unavailable");
        var ids = new HashSet<String>();
        for (var name : args) {
            var file = Path.of(name);
            var json = Files.readString(file);
            if (file.getFileName().toString().startsWith("prologue_")) {
                var tree = DialogueSpecJsonReader.read(json);
                var result = new DialogueSpecValidator().validate(tree);
                for (var issue : result.getIssues())
                    System.out.println(issue.severity + " " + issue.path + " " + issue.message);
                if (result.hasErrors() || tree.nodes.size() != 4 || !ids.add(tree.id))
                    throw new AssertionError(file);
                System.out.println("PASS dialogue " + tree.id);
            } else {
                var quest = QuestSpecJsonReader.read(json);
                var result = new QuestSpecValidator().validate(quest);
                for (var issue : result.getIssues())
                    System.out.println(issue.severity + " " + issue.path + " " + issue.message);
                if (result.hasErrors() || !ids.add(quest.id)
                    || quest.phases.size() != 1 || quest.phases.get(0).trackingMarks.size() != 1)
                    throw new AssertionError(file);
                System.out.println("PASS quest " + quest.id);
            }
        }
        if (ids.size() != 5) throw new AssertionError("Expected four trees and one tracker");
    }
}
