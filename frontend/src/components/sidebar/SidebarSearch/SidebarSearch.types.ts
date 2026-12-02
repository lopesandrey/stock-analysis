export type SidebarSearchProps = {
  searchInput: string;
  searchQuery: string;
  isFetching: boolean;
  onSearchInputChange: (value: string) => void;
  onSubmit: () => void;
  onClear: () => void;
};
