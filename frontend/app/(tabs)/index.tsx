import { useMemo, useState, type ReactNode } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TextInput,
  TouchableOpacity,
  Dimensions,
} from 'react-native';
import { StatusBar } from 'expo-status-bar';

type Revision = {
  id: string;
  label: string;
  summary: string;
};

type Message = {
  id: string;
  role: 'user' | 'assistant';
  content: string;
};

type Section = {
  id: string;
  title: string;
  body: string;
  status?: string;
};

const sampleRevisions: Revision[] = [
  { id: 'rev-3', label: 'v3', summary: 'Expanded relationship timing and refined remedies' },
  { id: 'rev-2', label: 'v2', summary: 'Added nakshatra detail and cleaned repetition' },
  { id: 'rev-1', label: 'v1', summary: 'Initial full reading from the pipeline' },
];

const sampleMessages: Message[] = [
  {
    id: 'm1',
    role: 'user',
    content: 'Expand the second house and make the money section more practical.',
  },
  {
    id: 'm2',
    role: 'assistant',
    content:
      'Done. I created a new revision and deepened the wealth theme, speech patterns, and family-resource dynamics while keeping the chart grounding intact.',
  },
  {
    id: 'm3',
    role: 'user',
    content: 'Now make the Moon section more emotionally intelligent and less generic.',
  },
];

const sampleSections: Section[] = [
  {
    id: 's1',
    title: 'Cosmic Blueprint',
    status: 'Core',
    body:
      'Cancer rising gives the life path a protective, intuitive, and emotionally responsive tone. Pushya adds nourishment, duty, and a deep instinct to care for what must be preserved. This is not a superficial chart. It is a chart that learns through depth, responsibility, and inner weather.',
  },
  {
    id: 's2',
    title: 'Mind & Emotional Patterning',
    status: 'Expanded',
    body:
      'The Moon in Scorpio in Anuradha points to emotional intensity, loyalty, and the need for profound trust before true openness. The inner world is observant and strategic. When healthy, this placement becomes psychological insight and resilience. When strained, it can become secrecy, overcontrol, or silent pressure.',
  },
  {
    id: 's3',
    title: 'Career & Contribution',
    status: 'Revised',
    body:
      'Career fulfillment comes when work combines responsibility, discernment, and meaningful impact. This chart does not thrive in shallow environments. It does better where complexity, trust, and long-horizon value matter. Leadership here is earned through depth and steadiness, not noise.',
  },
  {
    id: 's4',
    title: 'Resources, Family & Second House',
    status: 'Expanded',
    body:
      'The second-house story is not only about money. It is also about continuity, voice, values, and how security is built over time. The healthiest path is deliberate financial architecture: fewer scattered bets, more durable assets, more conscious speech, and cleaner emotional links around family resources.',
  },
  {
    id: 's5',
    title: 'Remedies & Alignment',
    status: 'Draft',
    body:
      'The remedies should not feel ornamental. They should regulate the emotional field, stabilize focus, and support disciplined expression. Practical rhythm will matter more than dramatic intensity: sleep hygiene, consistent mantra or prayer, structured review cycles, and service with boundaries.',
  },
];

const quickPrompts = [
  'Expand the second house',
  'Rewrite the Moon section',
  'Add next dasha timing',
  'Make career more practical',
];

export default function WorkspaceScreen() {
  const [draftMessage, setDraftMessage] = useState('');
  const [messages, setMessages] = useState(sampleMessages);
  const [activeRevisionId, setActiveRevisionId] = useState(sampleRevisions[0]?.id ?? 'rev-3');
  const [composeMode, setComposeMode] = useState<'question' | 'edit'>('question');
  const width = Dimensions.get('window').width;
  const isWide = width >= 1180;
  const isMedium = width >= 900;
  const isMobile = !isMedium;

  const workspaceTitle = useMemo(() => 'Luiz Bueno — Living Reading Workspace', []);
  const revisions = useMemo(
    () => sampleRevisions.map((revision) => ({ ...revision, active: revision.id === activeRevisionId })),
    [activeRevisionId]
  );

  const applyPrompt = (prompt: string) => {
    setDraftMessage(prompt);
  };

  const handleRevisionSelect = (revisionId: string) => {
    setActiveRevisionId(revisionId);
    const revision = sampleRevisions.find((item) => item.id === revisionId);
    if (revision) {
      setDraftMessage(`Compare the active reading with ${revision.label.toUpperCase()} and summarize what changed.`);
    }
  };

  const handleGenerateReading = () => {
    setComposeMode('edit');
    setDraftMessage('Generate a full chart-grounded Vedic reading using the current workspace data.');
  };

  const handleExportPdf = () => {
    setComposeMode('edit');
    setDraftMessage('Export the active reading as a polished PDF artifact.');
  };

  const handleRevisionHistory = () => {
    setComposeMode('question');
    setDraftMessage('Show me what changed between the latest revisions.');
  };

  const handleSend = () => {
    const trimmed = draftMessage.trim();
    if (!trimmed) return;

    const nextUserMessage: Message = {
      id: `m-user-${Date.now()}`,
      role: 'user',
      content: trimmed,
    };

    const nextAssistantMessage: Message = {
      id: `m-assistant-${Date.now()}`,
      role: 'assistant',
      content:
        composeMode === 'question'
          ? 'Question captured in the workspace shell. The next step is wiring this composer to the real backend so the answer updates the reading artifact.'
          : 'Edit request captured in the workspace shell. The next step is wiring this action to create a real reading revision through the backend pipeline.',
    };

    setMessages((current) => [...current, nextUserMessage, nextAssistantMessage]);
    setDraftMessage('');
  };

  const renderTopBar = () => (
    <View style={styles.topBar}>
      <View>
        <Text style={styles.eyebrow}>SUPER VEDIC ASTROLOGY</Text>
        <Text style={styles.topTitle}>{workspaceTitle}</Text>
        <Text style={styles.topSubtitle}>
          A chart-grounded reading workspace where chat updates the artifact instead of dying in history.
        </Text>
      </View>

      <View style={styles.topActions}>
        <TouchableOpacity style={styles.secondaryButton} onPress={handleRevisionHistory}>
          <Text style={styles.secondaryButtonText}>Revision History</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.secondaryButton} onPress={handleExportPdf}>
          <Text style={styles.secondaryButtonText}>Export PDF</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.primaryButton} onPress={handleGenerateReading}>
          <Text style={styles.primaryButtonText}>Generate Reading</Text>
        </TouchableOpacity>
      </View>
    </View>
  );

  const renderSidebarCards = () => (
    <>
      <Card title="Chart Profile">
        <Text style={styles.profileName}>Luiz Bueno</Text>
        <Text style={styles.profileMeta}>15 Mar 1982 · 15:55 · São Paulo</Text>
        <Text style={styles.profileMeta}>Cancer Asc · Pushya Pada 4 · Moon in Anuradha</Text>
      </Card>

      <Card title="Workspace Mode">
        <Text style={styles.cardParagraph}>
          This shell is the first step toward a Cursor-like reading editor. The reading is the product, and the chat operates on the reading.
        </Text>
      </Card>

      <Card title="Revisions">
        {revisions.map((revision) => (
          <TouchableOpacity
            key={revision.id}
            style={[styles.revisionItem, revision.active && styles.revisionItemActive]}
            onPress={() => handleRevisionSelect(revision.id)}>
            <View style={styles.revisionHeaderRow}>
              <Text style={styles.revisionLabel}>{revision.label}</Text>
              <Text style={[styles.revisionBadge, revision.active && styles.revisionBadgeActive]}>
                {revision.active ? 'Active' : 'Saved'}
              </Text>
            </View>
            <Text style={styles.revisionSummary}>{revision.summary}</Text>
          </TouchableOpacity>
        ))}
      </Card>

      <Card title="Sections">
        {sampleSections.map((section) => (
          <TouchableOpacity
            key={section.id}
            style={styles.sectionIndexRow}
            onPress={() => applyPrompt(`Deepen the section "${section.title}" and keep it chart-grounded.`)}>
            <Text style={styles.sectionIndexTitle}>{section.title}</Text>
            <Text style={styles.sectionIndexStatus}>{section.status}</Text>
          </TouchableOpacity>
        ))}
      </Card>
    </>
  );

  const renderDocumentCards = () => (
    <Card title="Reading Document" rightLabel={`${activeRevisionId.toUpperCase()} active`}>
      <Text style={styles.documentLead}>
        This center pane is the living artifact. Every meaningful change should become a new revision, not just another disposable chat answer.
      </Text>

      {sampleSections.map((section) => (
        <View key={section.id} style={styles.documentSection}>
          <View style={styles.documentSectionHeader}>
            <Text style={styles.documentSectionTitle}>{section.title}</Text>
            <Text style={styles.documentSectionStatus}>{section.status}</Text>
          </View>
          <Text style={styles.documentSectionBody}>{section.body}</Text>
          <View style={styles.inlineActions}>
            <TouchableOpacity
              style={styles.inlineChip}
              onPress={() => applyPrompt(`Deepen the section "${section.title}" with more chart detail.`)}>
              <Text style={styles.inlineChipText}>Deepen</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={styles.inlineChip}
              onPress={() => applyPrompt(`Rewrite the section "${section.title}" with clearer language.`)}>
              <Text style={styles.inlineChipText}>Rewrite</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={styles.inlineChip}
              onPress={() => {
                setComposeMode('question');
                applyPrompt(`Ask a focused question about the section "${section.title}".`);
              }}>
              <Text style={styles.inlineChipText}>Ask About This</Text>
            </TouchableOpacity>
          </View>
        </View>
      ))}
    </Card>
  );

  const renderThreadCards = () => (
    <>
      <Card title="Instruction Thread" rightLabel="artifact-aware">
        <Text style={styles.cardParagraph}>
          Follow-up requests should either answer from the chart or create a new revision of the reading.
        </Text>

        <View style={styles.quickPromptWrap}>
          {quickPrompts.map((prompt) => (
            <TouchableOpacity key={prompt} style={styles.quickPromptChip} onPress={() => applyPrompt(prompt)}>
              <Text style={styles.quickPromptText}>{prompt}</Text>
            </TouchableOpacity>
          ))}
        </View>

        <View style={styles.messageList}>
          {messages.map((message) => (
            <View
              key={message.id}
              style={[
                styles.messageBubble,
                message.role === 'user' ? styles.userBubble : styles.assistantBubble,
              ]}>
              <Text style={styles.messageRole}>{message.role === 'user' ? 'You' : 'Super Vedic'}</Text>
              <Text style={styles.messageText}>{message.content}</Text>
            </View>
          ))}
        </View>
      </Card>

      <Card title="Ask or Edit">
        <Text style={styles.modeLabel}>{composeMode === 'question' ? 'Question mode' : 'Edit revision mode'}</Text>
        <TextInput
          style={styles.composer}
          multiline
          placeholder="Example: Expand the second house and make the financial advice more concrete."
          placeholderTextColor="#6f6a88"
          value={draftMessage}
          onChangeText={setDraftMessage}
        />
        <View style={styles.composerActions}>
          <TouchableOpacity style={styles.secondaryButtonSmall} onPress={() => setComposeMode('question')}>
            <Text style={styles.secondaryButtonText}>Question</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.secondaryButtonSmall} onPress={() => setComposeMode('edit')}>
            <Text style={styles.secondaryButtonText}>Edit Revision</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.primaryButtonSmall} onPress={handleSend}>
            <Text style={styles.primaryButtonText}>Send</Text>
          </TouchableOpacity>
        </View>
      </Card>
    </>
  );

  if (isMobile) {
    return (
      <ScrollView style={styles.mobileScroll} contentContainerStyle={styles.mobileContent}>
        <StatusBar style="light" />
        {renderTopBar()}
        <View style={styles.mobileSectionStack}>{renderSidebarCards()}</View>
        <View style={styles.mobileSectionStack}>{renderDocumentCards()}</View>
        <View style={styles.mobileSectionStack}>{renderThreadCards()}</View>
      </ScrollView>
    );
  }

  return (
    <View style={styles.screen}>
      <StatusBar style="light" />
      {renderTopBar()}

      <View style={[styles.workspace, !isWide && styles.workspaceStacked]}>
        <View style={[styles.sidebar, !isWide && styles.fullWidthPanel]}>
          <ScrollView contentContainerStyle={styles.columnContent}>{renderSidebarCards()}</ScrollView>
        </View>

        <View style={[styles.centerPane, !isWide && !isMedium && styles.fullWidthPanel]}>
          <ScrollView contentContainerStyle={styles.columnContent}>{renderDocumentCards()}</ScrollView>
        </View>

        <View style={[styles.chatPane, !isWide && styles.fullWidthPanel, !isWide && isMedium && styles.chatPaneMedium]}>
          <ScrollView contentContainerStyle={styles.columnContent}>{renderThreadCards()}</ScrollView>
        </View>
      </View>
    </View>
  );
}

function Card({
  title,
  rightLabel,
  children,
}: {
  title: string;
  rightLabel?: string;
  children: ReactNode;
}) {
  return (
    <View style={styles.card}>
      <View style={styles.cardHeader}>
        <Text style={styles.cardTitle}>{title}</Text>
        {rightLabel ? <Text style={styles.cardRightLabel}>{rightLabel}</Text> : null}
      </View>
      {children}
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: '#090813',
  },
  mobileScroll: {
    flex: 1,
    backgroundColor: '#090813',
  },
  mobileContent: {
    paddingBottom: 120,
  },
  mobileSectionStack: {
    paddingHorizontal: 16,
    paddingTop: 16,
    gap: 16,
  },
  topBar: {
    paddingTop: 58,
    paddingHorizontal: 20,
    paddingBottom: 18,
    borderBottomWidth: 1,
    borderBottomColor: '#1b1930',
    backgroundColor: '#0c0b17',
    gap: 16,
  },
  eyebrow: {
    color: '#9b8cff',
    fontSize: 11,
    letterSpacing: 1.4,
    fontWeight: '700',
    marginBottom: 8,
  },
  topTitle: {
    color: '#f7f4ff',
    fontSize: 28,
    fontWeight: '700',
    marginBottom: 8,
  },
  topSubtitle: {
    color: '#aba5c7',
    fontSize: 14,
    lineHeight: 21,
    maxWidth: 900,
  },
  topActions: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 10,
  },
  workspace: {
    flex: 1,
    flexDirection: 'row',
  },
  workspaceStacked: {
    flexDirection: 'column',
  },
  sidebar: {
    width: 300,
    borderRightWidth: 1,
    borderRightColor: '#151327',
    backgroundColor: '#0b0a15',
  },
  centerPane: {
    flex: 1,
    backgroundColor: '#090813',
  },
  chatPane: {
    width: 380,
    borderLeftWidth: 1,
    borderLeftColor: '#151327',
    backgroundColor: '#0b0a15',
  },
  chatPaneMedium: {
    width: '100%',
    borderLeftWidth: 0,
    borderTopWidth: 1,
    borderTopColor: '#151327',
  },
  fullWidthPanel: {
    width: '100%',
    borderRightWidth: 0,
  },
  columnContent: {
    padding: 16,
    gap: 16,
  },
  card: {
    backgroundColor: '#121022',
    borderWidth: 1,
    borderColor: '#201d36',
    borderRadius: 18,
    padding: 16,
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 14,
    gap: 12,
  },
  cardTitle: {
    color: '#f5f1ff',
    fontSize: 17,
    fontWeight: '700',
  },
  cardRightLabel: {
    color: '#9b8cff',
    fontSize: 12,
    fontWeight: '700',
    textTransform: 'uppercase',
  },
  cardParagraph: {
    color: '#b6afd0',
    fontSize: 14,
    lineHeight: 21,
  },
  profileName: {
    color: '#ffffff',
    fontSize: 18,
    fontWeight: '700',
    marginBottom: 6,
  },
  profileMeta: {
    color: '#a9a1c6',
    fontSize: 13,
    lineHeight: 19,
    marginBottom: 4,
  },
  revisionItem: {
    padding: 12,
    borderRadius: 14,
    backgroundColor: '#0d0c1a',
    borderWidth: 1,
    borderColor: '#24203d',
    marginBottom: 10,
  },
  revisionItemActive: {
    borderColor: '#8f7eff',
    backgroundColor: '#14112b',
  },
  revisionHeaderRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  revisionLabel: {
    color: '#f7f4ff',
    fontSize: 14,
    fontWeight: '700',
  },
  revisionBadge: {
    color: '#9990ba',
    fontSize: 11,
    fontWeight: '700',
    textTransform: 'uppercase',
  },
  revisionBadgeActive: {
    color: '#a999ff',
  },
  revisionSummary: {
    color: '#b3abd0',
    fontSize: 13,
    lineHeight: 19,
  },
  sectionIndexRow: {
    paddingVertical: 10,
    borderBottomWidth: 1,
    borderBottomColor: '#211d35',
  },
  sectionIndexTitle: {
    color: '#f4f0ff',
    fontSize: 14,
    fontWeight: '600',
    marginBottom: 4,
  },
  sectionIndexStatus: {
    color: '#9a90bf',
    fontSize: 12,
  },
  documentLead: {
    color: '#cbc3e6',
    fontSize: 14,
    lineHeight: 22,
    marginBottom: 18,
  },
  documentSection: {
    paddingTop: 14,
    paddingBottom: 18,
    borderTopWidth: 1,
    borderTopColor: '#211d34',
  },
  documentSectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    gap: 12,
    marginBottom: 10,
  },
  documentSectionTitle: {
    flex: 1,
    color: '#fffaf3',
    fontSize: 20,
    fontWeight: '700',
  },
  documentSectionStatus: {
    color: '#b59cff',
    fontSize: 12,
    textTransform: 'uppercase',
    fontWeight: '700',
    marginTop: 4,
  },
  documentSectionBody: {
    color: '#d4cee9',
    fontSize: 15,
    lineHeight: 24,
  },
  inlineActions: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginTop: 14,
  },
  inlineChip: {
    backgroundColor: '#1a1730',
    borderColor: '#2a2545',
    borderWidth: 1,
    borderRadius: 999,
    paddingHorizontal: 12,
    paddingVertical: 8,
  },
  inlineChipText: {
    color: '#d9d1f3',
    fontSize: 12,
    fontWeight: '600',
  },
  quickPromptWrap: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginTop: 6,
    marginBottom: 16,
  },
  quickPromptChip: {
    backgroundColor: '#171428',
    borderWidth: 1,
    borderColor: '#292443',
    borderRadius: 999,
    paddingHorizontal: 10,
    paddingVertical: 7,
  },
  quickPromptText: {
    color: '#d2caef',
    fontSize: 12,
  },
  messageList: {
    gap: 10,
  },
  messageBubble: {
    borderRadius: 16,
    padding: 12,
  },
  userBubble: {
    backgroundColor: '#18152c',
    borderWidth: 1,
    borderColor: '#2a2545',
  },
  assistantBubble: {
    backgroundColor: '#111020',
    borderWidth: 1,
    borderColor: '#201c37',
  },
  messageRole: {
    color: '#a596ea',
    fontSize: 11,
    fontWeight: '700',
    textTransform: 'uppercase',
    marginBottom: 6,
  },
  messageText: {
    color: '#ece6ff',
    fontSize: 14,
    lineHeight: 21,
  },
  modeLabel: {
    color: '#a596ea',
    fontSize: 12,
    fontWeight: '700',
    marginBottom: 10,
    textTransform: 'uppercase',
  },
  composer: {
    minHeight: 120,
    borderRadius: 16,
    backgroundColor: '#0d0c1a',
    borderWidth: 1,
    borderColor: '#26213f',
    padding: 14,
    color: '#f1ecff',
    textAlignVertical: 'top',
    fontSize: 14,
    lineHeight: 21,
  },
  composerActions: {
    marginTop: 12,
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 10,
    justifyContent: 'flex-end',
  },
  primaryButton: {
    backgroundColor: '#8e72ff',
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 12,
  },
  primaryButtonSmall: {
    backgroundColor: '#8e72ff',
    paddingHorizontal: 14,
    paddingVertical: 10,
    borderRadius: 12,
  },
  primaryButtonText: {
    color: '#fff',
    fontSize: 14,
    fontWeight: '700',
  },
  secondaryButton: {
    backgroundColor: '#171428',
    borderWidth: 1,
    borderColor: '#2a2545',
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 12,
  },
  secondaryButtonSmall: {
    backgroundColor: '#171428',
    borderWidth: 1,
    borderColor: '#2a2545',
    paddingHorizontal: 12,
    paddingVertical: 10,
    borderRadius: 12,
  },
  secondaryButtonText: {
    color: '#ddd5fb',
    fontSize: 13,
    fontWeight: '600',
  },
});
