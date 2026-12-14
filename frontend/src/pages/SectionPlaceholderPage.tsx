import '../styles/dashboard.css';

interface SectionPlaceholderPageProps {
  title: string;
  description: string;
  plannedFeatures: string[];
}

export function SectionPlaceholderPage({ title, description, plannedFeatures }: SectionPlaceholderPageProps) {
  return (
    <>
      <div className="page-header">
        <h1>{title}</h1>
        <p>{description}</p>
      </div>
      <div className="page-card placeholder-card">
        <h2>Раздел готовится к наполнению</h2>
        <p>Каркас приложения, авторизация и разграничение прав уже работают. На следующем этапе здесь появятся:</p>
        <ul className="mode-list" style={{ marginTop: '1rem' }}>
          {plannedFeatures.map((feature) => (
            <li key={feature}>{feature}</li>
          ))}
        </ul>
      </div>
    </>
  );
}
