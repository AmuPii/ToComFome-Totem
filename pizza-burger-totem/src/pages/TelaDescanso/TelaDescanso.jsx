import { useNavigate } from 'react-router-dom';

import BrandHeader from './BrandHeader';
import CategoryList from './CategoryList';
import Clock from './Clock';
import FloatingCrumbs from './FloatingCrumbs';
import HandIcon from './HandIcon';
import TouchButton from './TouchButton';
import useCatalogStore from '../../store/useCatalogStore';

export default function TelaDescanso() {
  const navigate = useNavigate();
  const settings = useCatalogStore((s) => s.settings);

  const firstName = settings['brand.first_name'] || 'PIZZA';
  const secondName = settings['brand.second_name'] || 'BURGER';
  const tagline = settings['brand.tagline'] || 'Duas paixões, um só lugar';
  const headline =
    settings['rest.headline'] ||
    'Escolha seus sabores favoritos e monte seu pedido do seu jeito.';
  const ctaLabel = settings['rest.cta_label'] || 'Toque para pedir';
  const categories = Array.isArray(settings['rest.categories'])
    ? settings['rest.categories']
    : ['Pizzas', 'Hambúrgueres', 'Combos'];

  return (
    <main
      onClick={() => navigate('/lanches')}
      className="relative flex min-h-screen min-h-svh w-full cursor-pointer flex-col items-center justify-center overflow-hidden bg-[#FFF7ED] px-6 py-16 text-center"
    >
      <FloatingCrumbs />

      <div className="absolute right-6 top-6 z-10 sm:right-10 sm:top-8">
        <Clock className="text-sm font-bold tabular-nums text-[#6B625A] sm:text-base" />
      </div>

      <div className="relative z-10 flex w-full max-w-2xl flex-col items-center">
        <BrandHeader
          firstName={firstName}
          secondName={secondName}
          tagline={tagline}
        />

        <p className="mt-8 max-w-lg text-lg font-medium leading-relaxed text-[#51463D] sm:text-xl">
          {headline}
        </p>

        <TouchButton
          className="mt-10"
          icon={<HandIcon className="h-8 w-8" />}
          onClick={() => navigate('/lanches')}
        >
          {ctaLabel}
        </TouchButton>

        <CategoryList
          className="mt-10 flex-wrap justify-center text-[#75685D]"
          items={categories}
        />
      </div>
    </main>
  );
}
