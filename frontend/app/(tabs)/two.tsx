import { View, Text, StyleSheet, ScrollView, Dimensions } from 'react-native';

const { width } = Dimensions.get('window');

export default function ChartScreen() {
  // Placeholder data - will come from API
  const chartData = {
    name: 'Sample Chart',
    birthDate: '1990-01-15',
    birthTime: '14:30',
    ayanamsa: 24.21,
    ascendant: {
      name: 'Ascendant',
      rashi: 'Leo',
      degree: '15°23\'45"',
      nakshatra: 'P.Phalguni',
      pada: 2,
    },
    planets: [
      { name: 'Sun', rashi: 'Capricorn', degree: '25°12\'30"', house: 6, retrograde: false },
      { name: 'Moon', rashi: 'Pisces', degree: '10°45\'15"', house: 8, retrograde: false },
      { name: 'Mars', rashi: 'Scorpio', degree: '5°30\'00"', house: 4, retrograde: false },
      { name: 'Mercury', rashi: 'Sagittarius', degree: '18°20\'45"', house: 5, retrograde: true },
      { name: 'Jupiter', rashi: 'Cancer', degree: '12°15\'30"', house: 12, retrograde: false },
      { name: 'Venus', rashi: 'Aquarius', degree: '8°50\'20"', house: 7, retrograde: false },
      { name: 'Saturn', rashi: 'Capricorn', degree: '20°10\'15"', house: 6, retrograde: true },
      { name: 'Rahu', rashi: 'Gemini', degree: '15°30\'00"', house: 11, retrograde: true },
      { name: 'Ketu', rashi: 'Sagittarius', degree: '15°30\'00"', house: 5, retrograde: true },
    ],
    dasha: {
      current: 'Saturn/Venus',
      period: '2024-2027',
      next: 'Saturn/Sun',
      nextPeriod: '2027-2028',
    },
  };

  const renderPlanet = (planet: any, index: number) => (
    <View key={index} style={styles.planetRow}>
      <View style={styles.planetNameContainer}>
        <Text style={styles.planetName}>{planet.name}</Text>
        {planet.retrograde && <Text style={styles.retrograde}>R</Text>}
      </View>
      <Text style={styles.planetRashi}>{planet.rashi}</Text>
      <Text style={styles.planetDegree}>{planet.degree}</Text>
      <Text style={styles.planetHouse}>H{planet.house}</Text>
    </View>
  );

  return (
    <ScrollView style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <Text style={styles.title}>📊 Chart Analysis</Text>
        <Text style={styles.subtitle}>{chartData.name}</Text>
        <Text style={styles.birthInfo}>
          {chartData.birthDate} • {chartData.birthTime}
        </Text>
      </View>

      {/* Ascendant Card */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>Lagna (Ascendant)</Text>
        <View style={styles.ascendantContainer}>
          <Text style={styles.ascendantRashi}>{chartData.ascendant.rashi}</Text>
          <Text style={styles.ascendantDegree}>{chartData.ascendant.degree}</Text>
          <Text style={styles.ascendantNakshatra}>
            {chartData.ascendant.nakshatra} Pada {chartData.ascendant.pada}
          </Text>
        </View>
      </View>

      {/* Planetary Positions */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>Planetary Positions</Text>
        <View style={styles.planetHeader}>
          <Text style={styles.headerCell}>Planet</Text>
          <Text style={styles.headerCell}>Rashi</Text>
          <Text style={styles.headerCell}>Degree</Text>
          <Text style={styles.headerCell}>House</Text>
        </View>
        {chartData.planets.map((planet, index) => renderPlanet(planet, index))}
      </View>

      {/* Current Dasha */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>Current Dasha Period</Text>
        <View style={styles.dashaContainer}>
          <View style={styles.dashaItem}>
            <Text style={styles.dashaLabel}>Current</Text>
            <Text style={styles.dashaValue}>{chartData.dasha.current}</Text>
            <Text style={styles.dashaPeriod}>{chartData.dasha.period}</Text>
          </View>
          <View style={styles.dashaDivider} />
          <View style={styles.dashaItem}>
            <Text style={styles.dashaLabel}>Next</Text>
            <Text style={styles.dashaValue}>{chartData.dasha.next}</Text>
            <Text style={styles.dashaPeriod}>{chartData.dasha.nextPeriod}</Text>
          </View>
        </View>
      </View>

      {/* AI Reading Preview */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>🤖 AI Reading Preview</Text>
        <Text style={styles.readingText}>
          Your chart shows a strong emphasis on the 6th house with Sun and Saturn in Capricorn, suggesting a life focused on service, health, and overcoming obstacles. Mercury retrograde in Sagittarius indicates a thoughtful communicator who may revisit past ideas...
        </Text>
        <Text style={styles.readingNote}>
          Full reading available after agent synthesis completes
        </Text>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0a0a1a',
  },
  header: {
    paddingTop: 60,
    paddingBottom: 20,
    paddingHorizontal: 20,
    alignItems: 'center',
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 18,
    color: '#fff',
    fontWeight: '600',
  },
  birthInfo: {
    fontSize: 14,
    color: '#888',
    marginTop: 4,
  },
  card: {
    backgroundColor: '#1a1a2e',
    margin: 16,
    marginTop: 0,
    borderRadius: 16,
    padding: 20,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 16,
  },
  ascendantContainer: {
    alignItems: 'center',
  },
  ascendantRashi: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#6366f1',
    marginBottom: 4,
  },
  ascendantDegree: {
    fontSize: 18,
    color: '#fff',
    marginBottom: 4,
  },
  ascendantNakshatra: {
    fontSize: 14,
    color: '#888',
  },
  planetHeader: {
    flexDirection: 'row',
    paddingBottom: 8,
    borderBottomWidth: 1,
    borderBottomColor: '#333',
    marginBottom: 8,
  },
  headerCell: {
    flex: 1,
    fontSize: 12,
    color: '#888',
    fontWeight: '600',
  },
  planetRow: {
    flexDirection: 'row',
    paddingVertical: 10,
    borderBottomWidth: 1,
    borderBottomColor: '#222',
  },
  planetNameContainer: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
  },
  planetName: {
    fontSize: 14,
    color: '#fff',
    fontWeight: '600',
  },
  retrograde: {
    fontSize: 10,
    color: '#ef4444',
    marginLeft: 4,
    fontWeight: 'bold',
  },
  planetRashi: {
    flex: 1,
    fontSize: 14,
    color: '#aaa',
  },
  planetDegree: {
    flex: 1.5,
    fontSize: 12,
    color: '#888',
  },
  planetHouse: {
    flex: 0.5,
    fontSize: 14,
    color: '#6366f1',
    fontWeight: '600',
    textAlign: 'right',
  },
  dashaContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  dashaItem: {
    flex: 1,
    alignItems: 'center',
  },
  dashaDivider: {
    width: 1,
    height: 60,
    backgroundColor: '#333',
  },
  dashaLabel: {
    fontSize: 12,
    color: '#888',
    marginBottom: 4,
  },
  dashaValue: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#6366f1',
    marginBottom: 4,
  },
  dashaPeriod: {
    fontSize: 12,
    color: '#aaa',
  },
  readingText: {
    fontSize: 14,
    color: '#ccc',
    lineHeight: 22,
    marginBottom: 12,
  },
  readingNote: {
    fontSize: 12,
    color: '#6366f1',
    fontStyle: 'italic',
  },
});
