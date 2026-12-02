/* Mostra a foto (`image`) quando existir; senão usa o emoji como reserva */
export default function Media({ image, emoji, alt = "", imgClassName = "", emojiClassName = "" }) {
  if (image) {
    return <img src={image} alt={alt} draggable={false} className={`select-none object-contain ${imgClassName}`} />;
  }
  return <span className={`select-none ${emojiClassName}`}>{emoji}</span>;
}
