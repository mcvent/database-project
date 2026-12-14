export interface TabItem<T extends string = string> {
  value: T;
  label: string;
}

interface TabsProps<T extends string = string> {
  items: Array<TabItem<T>>;
  activeValue: T;
  onChange: (value: T) => void;
  ariaLabel: string;
}

export function Tabs<T extends string = string>({ items, activeValue, onChange, ariaLabel }: TabsProps<T>) {
  return (
    <div className="tabs-bar" role="tablist" aria-label={ariaLabel}>
      {items.map((item) => {
        const isActive = item.value === activeValue;
        return (
          <button
            key={item.value}
            type="button"
            role="tab"
            aria-selected={isActive}
            className={`tabs-bar__item${isActive ? ' tabs-bar__item--active' : ''}`}
            onClick={() => onChange(item.value)}
          >
            {item.label}
          </button>
        );
      })}
    </div>
  );
}
